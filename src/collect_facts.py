"""Bounded seed-only Wikidata acquisition; see README for support policy."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
from urllib.parse import quote
from uuid import uuid4

import yaml
from pydantic import ValidationError
from src.deduplicate import fact_id
from src.io_utils import write_csv
from src.normalize import normalize_text, valid_pid, valid_qid, vietnamese_label, vietnamese_aliases
from src.temporal import classify_statement
from src.schemas import KnowledgeFact
from src.wikidata_client import WikidataClient, WikimediaError
from src.cache import CachedClient


def now():
    return datetime.now(timezone.utc).isoformat()


def load_config(path):
    with open(path, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    c = cfg["collection"]
    if not c.get("contact") or not c.get("user_agent"):
        raise ValueError("A real operator contact and User-Agent are required")
    for domain in c["domains"]:
        if not c["seeds"].get(domain) or not c["properties"].get(domain):
            raise ValueError(f"Empty seed/property list: {domain}")
        if not all(valid_qid(q) for q in c["seeds"][domain]):
            raise ValueError("Invalid QID")
        if not all(valid_pid(p) for p in c["properties"][domain]):
            raise ValueError("Invalid PID")
    return cfg


def requests_for(ids):
    ids = sorted(set(ids))
    for i in range(0, len(ids), 50):
        yield ids[i:i + 50]


def parse_statement(subject, pid, statement, entities, domain, retrieved_at):
    """Return (fact, rejection reason), preserving full value and metadata."""
    if statement.get("rank") not in ("normal", "preferred"):
        return None, "deprecated_or_invalid_rank"
    qualifiers = statement.get("qualifiers", {})
    temporal_class = classify_statement(pid, statement)
    if temporal_class == "UNSUPPORTED":
        return None, "unsupported_relation"
    snak = statement.get("mainsnak", {})
    if snak.get("snaktype") != "value":
        return None, "missing_value"
    datatype = snak.get("datatype")
    value = snak.get("datavalue", {}).get("value")
    subject_vi = vietnamese_label(entities.get(subject, {}).get("labels", {}))
    relation_vi = vietnamese_label(entities.get(pid, {}).get("labels", {}))
    if not subject_vi or not relation_vi:
        return None, "missing_vietnamese_label"
    oid = None
    if datatype == "wikibase-item" and isinstance(value, dict):
        oid = value.get("id")
        if not isinstance(oid, str) or not valid_qid(oid):
            return None, "invalid_object_id"
        object_vi = vietnamese_label(entities.get(oid, {}).get("labels", {}))
        if not object_vi:
            return None, "missing_vietnamese_label"
    elif datatype == "time" and isinstance(value, dict) and isinstance(value.get("time"), str):
        object_vi = value["time"]
    elif datatype == "quantity" and isinstance(value, dict) and isinstance(value.get("amount"), str):
        object_vi = value["amount"]
    else:
        return None, "unsupported_datatype"
    sid = statement.get("id")
    if not isinstance(sid, str) or not sid:
        return None, "missing_statement_id"
    article = entities.get(subject, {}).get("sitelinks", {}).get("viwiki", {}).get("title")
    wiki_url = "https://vi.wikipedia.org/wiki/" + quote(article.replace(" ", "_")) if article else None
    try:
        fact = KnowledgeFact(fact_id=fact_id(subject, pid, value, qualifiers),
            subject_id=subject, subject_vi=subject_vi, relation_id=pid, relation_vi=relation_vi,
            object_id=oid, object_vi=normalize_text(object_vi), source_url=f"https://www.wikidata.org/wiki/{subject}",
            source_language="mul", source_type="wikidata_statement", retrieved_at=retrieved_at,
            snapshot_date=None, evidence_status="unverified" if wiki_url else "missing",
            object_datatype=datatype, original_object_value=value, wikipedia_url=wiki_url,
            statement_rank=statement["rank"], statement_id=sid, qualifiers=qualifiers,
            references=statement.get("references", []), domain=domain,
            temporal_class=temporal_class, qa_eligible=False,
            subject_aliases_vi=vietnamese_aliases(entities.get(subject, {}).get("aliases", {})),
            object_aliases_vi=vietnamese_aliases(entities.get(oid, {}).get("aliases", {})) if oid else [],
            subject_original_labels=entities.get(subject, {}).get("labels", {}),
            object_original_labels=entities.get(oid, {}).get("labels", {}) if oid else {},
            statement_ids=[sid])
    except (ValidationError, TypeError, ValueError):
        return None, "invalid_schema"
    return fact, None


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/config.yaml")
    parser.add_argument("--limit", type=int, default=100)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args(argv)
    cfg = load_config(args.config)
    c = cfg["collection"]
    if not 1 <= args.limit <= c["target_max_facts"]:
        parser.error("limit must be between 1 and target_max_facts")
    print("Seed-only Wikidata Action API collection:")
    for domain in c["domains"]:
        print(f"  {domain}: seeds={c['seeds'][domain]} properties={c['properties'][domain]}")
    if args.dry_run:
        return 0
    output = Path(cfg["paths"]["facts"])
    stats_path = Path(c["stats_path"])
    if output.exists() or stats_path.exists():
        raise FileExistsError("facts or stats already exist; refusing to overwrite")
    started = now()
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S") + "-" + uuid4().hex[:8]
    rawdir = Path(c["raw_path"]) / run_id
    rawdir.mkdir(parents=True, exist_ok=False)
    client = CachedClient(WikidataClient(c["user_agent"], c["contact"], c["request_timeout_seconds"], c["max_retries"], c["request_delay_seconds"]), Path("data/cache"), offline=args.offline)
    entities = {}
    entity_retrieved_at = {}
    request_number = 0
    def fetch(ids):
        nonlocal request_number
        for batch in requests_for(set(ids) - entities.keys()):
            params = {"action":"wbgetentities", "ids":"|".join(batch), "props":"labels|aliases|claims|sitelinks", "languages":"vi|en", "format":"json", "formatversion":"2"}
            response = client.get_json(c["api_endpoint"], params)
            if not isinstance(response.get("entities"), dict):
                raise WikimediaError("invalid wbgetentities response")
            request_number += 1
            (rawdir / f"{request_number:04d}.json").write_text(json.dumps({"endpoint":c["api_endpoint"], "params":params, "retrieved_at":client.last_retrieved_at, "cache_hit":client.last_cache_hit, "response":response}, ensure_ascii=False, indent=2), encoding="utf-8")
            entities.update(response["entities"])
            entity_retrieved_at.update({key: client.last_retrieved_at for key in response["entities"]})
    seeds = [q for d in c["domains"] for q in c["seeds"][d]]
    properties = [p for d in c["domains"] for p in c["properties"][d]]
    fetch(seeds + properties)
    target_ids = []
    for domain in c["domains"]:
        for q in c["seeds"][domain]:
            for p in c["properties"][domain]:
                for st in entities.get(q, {}).get("claims", {}).get(p, []):
                    v = st.get("mainsnak", {}).get("datavalue", {}).get("value")
                    if isinstance(v, dict) and valid_qid(str(v.get("id", ""))):
                        target_ids.append(v["id"])
    fetch(target_ids)
    facts, rejected, duplicate_count, seen = [], Counter(), 0, {}
    examined = 0
    rejected_records = []
    for domain in c["domains"]:
        for q in c["seeds"][domain]:
            for pid in c["properties"][domain]:
                for st in entities.get(q, {}).get("claims", {}).get(pid, []):
                    examined += 1
                    fact, reason = parse_statement(q, pid, st, entities, domain, entity_retrieved_at.get(q, started))
                    if reason:
                        rejected[reason] += 1
                        rejected_records.append({"subject": q, "property": pid, "domain": domain, "statement_id": st.get("id"), "reason": reason})
                    elif fact.fact_id in seen:
                        duplicate_count += 1
                        existing = seen[fact.fact_id]
                        existing.statement_ids = sorted(set(existing.statement_ids + fact.statement_ids))
                        known = {json.dumps(x, sort_keys=True) for x in existing.references}
                        existing.references.extend(x for x in fact.references if json.dumps(x, sort_keys=True) not in known)
                    elif len(facts) < args.limit:
                        seen[fact.fact_id] = fact
                        facts.append(fact)
                    else:
                        rejected["limit_reached"] += 1
    from src.review_queue import potential_conflicts
    conflicts = potential_conflicts(facts)
    for fact in facts:
        if f"{fact.subject_id}/{fact.relation_id}" in conflicts:
            fact.temporal_class = "CONFLICTED"
    facts.sort(key=lambda x: x.fact_id)
    (rawdir / "rejections.jsonl").write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rejected_records), encoding="utf-8")
    stats = {"run_id":run_id, "started_at":started, "completed_at":now(),
        "config_sha256":hashlib.sha256(Path(args.config).read_bytes()).hexdigest(),
        "source_endpoints":[c["api_endpoint"]], "statements_examined":examined,
        "accepted":len(facts), "rejected":dict(rejected), "duplicates":duplicate_count,
        "domain_counts":dict(Counter(x.domain for x in facts)),
        "property_counts":dict(Counter(x.relation_id for x in facts)),
        "datatype_counts":dict(Counter(x.object_datatype for x in facts)),
        "vietnamese_wikipedia_links":sum(x.wikipedia_url is not None for x in facts),
        "verified_evidence":sum(x.evidence_status == "verified" for x in facts),
        "pending_evidence":sum(x.evidence_status == "unverified" for x in facts),
        "missing_evidence":sum(x.evidence_status == "missing" for x in facts),
        "action_api_cache_hits":client.hits, "action_api_cache_misses":client.misses,
        "temporal_class_counts":dict(Counter(x.temporal_class for x in facts)),
        "warnings":["Live or cached Wikidata; no historical snapshot", "Wikipedia link is not statement verification"]}
    output.parent.mkdir(parents=True, exist_ok=True)
    temp = output.with_name(output.name + "." + run_id + ".tmp")
    write_csv(temp, facts, KnowledgeFact)
    temp_stats = stats_path.with_name(stats_path.name + "." + run_id + ".tmp")
    temp_stats.write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
    os.rename(temp, output)
    os.rename(temp_stats, stats_path)
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
