"""Potentially conflicting values and evidence review export."""
from collections import defaultdict
import csv
import json
from pathlib import Path
from src.schemas import KnowledgeFact


def potential_conflicts(facts: list[KnowledgeFact]) -> dict[str, list[str]]:
    groups = defaultdict(list)
    for f in facts:
        if f.relation_id in {"P569", "P570"}:
            groups[(f.subject_id, f.relation_id)].append(f)
    result = {}
    for key, group in groups.items():
        values = {json.dumps(f.original_object_value, sort_keys=True) for f in group}
        if len(values) > 1:
            result["/".join(key)] = sorted(f.statement_id for f in group if f.statement_id)
    return result


def write_review_queue(path: Path, facts: list[KnowledgeFact]) -> None:
    conflicts = potential_conflicts(facts)
    with path.open("x", encoding="utf-8-sig", newline="") as stream:
        fields = ["fact_id", "statement_id", "subject", "relation", "object", "evidence_url", "revision_id", "status", "reviewer", "notes"]
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for f in facts:
            conflicted = f"{f.subject_id}/{f.relation_id}" in conflicts
            writer.writerow({"fact_id":f.fact_id, "statement_id": f.statement_id,
                "subject":f.subject_vi, "relation":f.relation_vi, "object":f.object_vi,
                "evidence_url":str(f.wikipedia_url) if f.wikipedia_url else "", "revision_id":f.wikipedia_revision_id or "",
                "status":"CONFLICTED" if conflicted else "PENDING_REVIEW", "reviewer":"", "notes":""})
