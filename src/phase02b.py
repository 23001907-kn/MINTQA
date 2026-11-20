"""Bounded experimental SPARQL discovery and isolated Phase 02B run."""
import argparse
from datetime import datetime, timezone
import json
import hashlib
from pathlib import Path
import subprocess
import sys
from uuid import uuid4
import yaml
from src.cache import CachedClient
from src.collect_facts import load_config
from src.connectivity import connectivity
from src.discovery import parse_results, query_for
from src.io_utils import read_csv
from src.review_queue import potential_conflicts, write_review_queue
from src.schemas import KnowledgeFact
from src.wikidata_client import WikidataClient
from src.quality import check_facts, review_sample
from src.temporal_audit import audit


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--config',default='configs/config.yaml')
    parser.add_argument('--limit',type=int,default=100)
    parser.add_argument('--per-node-limit',type=int,default=15)
    parser.add_argument('--dry-run',action='store_true')
    parser.add_argument('--offline',action='store_true')
    args=parser.parse_args()
    cfg=load_config(args.config); c=cfg['collection']
    if not 1 <= args.limit <= 300 or not 1 <= args.per_node_limit <= 30:
        parser.error('limit or per-node-limit outside allowed range')
    if args.dry_run:
        for domain in c['domains']:
            for seed in c['seeds'][domain]:
                print(domain, query_for(seed,c['properties'][domain],args.per_node_limit))
        return
    run_id=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S')+'-'+uuid4().hex[:8]
    directory=Path('data/processed/runs')/run_id
    directory.mkdir(parents=True,exist_ok=False)
    cache=CachedClient(WikidataClient(c['user_agent'],c['contact'],c['request_timeout_seconds'],c['max_retries'],c['request_delay_seconds']),Path('data/cache'),ttl_seconds=86400,offline=args.offline)
    discovered={}
    for domain in c['domains']:
        candidates=set(c['seeds'][domain])
        for seed in c['seeds'][domain]:
            query=query_for(seed,c['properties'][domain],args.per_node_limit)
            response=cache.get_json(c['sparql_endpoint'],{'query':query,'format':'json'})
            edges=parse_results(response)
            discovered[f'{domain}/{seed}']={'query':query,'edges':edges}
            candidates.update(q for _,q in edges)
        c['seeds'][domain]=sorted(candidates)
    (directory/'discovery.json').write_text(json.dumps(discovered,ensure_ascii=False,indent=2),encoding='utf-8')
    cfg['paths']['facts']=str(directory/'facts.csv')
    c['stats_path']=str(directory/'collection_stats.json')
    config=directory/'config.yaml'
    config.write_text(yaml.safe_dump(cfg,allow_unicode=True,sort_keys=False),encoding='utf-8')
    command=[sys.executable,'-m','src.collect_facts','--config',str(config),'--limit',str(args.limit)]
    if args.offline: command.append('--offline')
    subprocess.run(command,check=True)
    facts=read_csv(directory/'facts.csv',KnowledgeFact)
    check_facts(facts)
    (directory/'connectivity_stats.json').write_text(json.dumps(connectivity(facts),ensure_ascii=False,indent=2),encoding='utf-8')
    (directory/'conflicts.json').write_text(json.dumps(potential_conflicts(facts),ensure_ascii=False,indent=2),encoding='utf-8')
    write_review_queue(directory/'evidence_review.csv',facts)
    write_review_queue(directory/'focused_review.csv',review_sample(facts))
    audit_stats = audit(Path('data/raw/20261119T095224-d6be6537'),directory/'temporal_audit.csv')
    (directory/'temporal_audit_stats.json').write_text(json.dumps(audit_stats,indent=2),encoding='utf8')
    manifest={'run_id':run_id,'configuration_fingerprint_sha256':hashlib.sha256(config.read_bytes()).hexdigest(),'completed_at':datetime.now(timezone.utc).isoformat(),
              'discovery_cache_hits':cache.hits,'discovery_cache_misses':cache.misses,
              'note':'Per-file publication; manifest written last; cache timestamps reflect original retrieval.',
              'outputs':['discovery.json','config.yaml','facts.csv','collection_stats.json','connectivity_stats.json','conflicts.json','evidence_review.csv','focused_review.csv','temporal_audit.csv','temporal_audit_stats.json']}
    (directory/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    print('Completed run:',directory)


if __name__=='__main__': main()
