"""Create Phase 03F handoff artifacts without creating review decisions."""
import argparse,csv,hashlib,json
from datetime import datetime,timezone
from pathlib import Path
from uuid import uuid4


def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--run-only',action='store_true');args=parser.parse_args()
    inputs=[Path('data/candidates/source_first_facts.jsonl'),Path('data/candidates/source_first_chains.jsonl'),Path('data/review/contradiction_review.csv'),Path('data/raw/phase03f_sources/metadata.json'),Path('docs/review_packets/phase03f_nguyen_du_review.md')]
    destinations={'phase03f_fact_decisions.csv':Path('data/review/phase03f_fact_decisions.csv'),'phase03f_chain_decisions.csv':Path('data/review/phase03f_chain_decisions.csv'),'phase03f_reviewable_chains.jsonl':Path('data/candidates/phase03f_reviewable_chains.jsonl'),'qa_ready_input_preview.jsonl':Path('data/candidates/qa_ready_input_preview.jsonl')}
    if not args.run_only and any(p.exists() for p in destinations.values()):raise FileExistsError('output exists; do not overwrite review data')
    facts=[json.loads(x) for x in inputs[0].read_text(encoding='utf8').splitlines() if x.strip()]; chains=[json.loads(x) for x in inputs[1].read_text(encoding='utf8').splitlines() if x.strip()]
    if any(x.get('human_decision')!='PENDING_REVIEW' for x in facts) or any(x.get('gold_eligible') for x in chains):raise ValueError('unexpected review state')
    runid=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S')+'-03f-'+uuid4().hex[:8];run=Path('data/processed/runs')/runid;run.mkdir(parents=True,exist_ok=False)
    columns=['review_id','target_id','reviewer_id','decision','reviewed_at','evidence_reference_ids','rationale','review_version','semantic_approval','supersedes_review_id']
    for name,ids in [('phase03f_fact_decisions.csv',[f['source_claim_id'] for f in facts]),('phase03f_chain_decisions.csv',[c['chain_id'] for c in chains])]:
        with (run/name).open('x',encoding='utf-8-sig',newline='') as stream:
            w=csv.DictWriter(stream,fieldnames=columns);w.writeheader()
            for target in ids:w.writerow({'target_id':target})
    (run/'phase03f_reviewable_chains.jsonl').write_text(''.join(json.dumps(c,ensure_ascii=False,sort_keys=True)+'\n' for c in chains if c['review_status']=='REVIEWABLE'),encoding='utf8')
    (run/'qa_ready_input_preview.jsonl').write_bytes(b'')
    params={'pending_representation':'blank decision and metadata','release_enabled':False,'qa_preview_policy':'empty until verified importer and gold-export integration'}
    manifest={'run_id':runid,'inputs':{str(p):digest(p) for p in inputs},'configuration':params,'config_sha256':hashlib.sha256(json.dumps(params,sort_keys=True).encode()).hexdigest(),'outputs':{name:digest(run/name) for name in destinations},'completed_at':datetime.now(timezone.utc).isoformat()}
    (run/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
    for name,path in ([] if args.run_only else destinations.items()):
        with path.open('xb') as out:out.write((run/name).read_bytes())
    print(json.dumps({'run':str(run),'facts':len(facts),'reviewable_chains':len(chains),'human_approved_facts':0,'human_approved_chains':0,'gold_eligible':0,'preview_count':0}))


if __name__=='__main__':main()
