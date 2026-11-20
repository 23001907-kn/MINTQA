"""Phase 03B chain triage and review preparation; no factual approval."""
import argparse,csv,hashlib,json,platform,time,tracemalloc
from collections import Counter,defaultdict
from datetime import datetime,timezone
from pathlib import Path
from uuid import uuid4
from src.chain_sampling import sample
from src.chain_semantics import classify
from src.chain_temporal import classify_chain
from src.chain_validation import validate_path
from src.generate_chains import chain_id
from src.io_utils import read_csv,read_jsonl,write_jsonl
from src.schemas import FactChain,KnowledgeFact,validate_chain_references


def digest(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--run-only',action='store_true'); args=ap.parse_args()
    source=Path('data/processed/runs/20261119T100153-03bc7f32/facts.csv')
    chain_path=Path('data/candidates/chain_candidates.jsonl'); review_path=Path('data/review/phase02d_review.csv')
    outputs={'chain_candidates_03b.jsonl':Path('data/candidates/chain_candidates_03b.jsonl'), 'chain_selected_03b.jsonl':Path('data/candidates/chain_selected_03b.jsonl'), 'chain_quality_stats.json':Path('data/processed/chain_quality_stats.json'), 'property_patterns.json':Path('data/processed/property_patterns.json'), 'chain_sampling_stats.json':Path('data/processed/chain_sampling_stats.json'), 'phase03b_chain_review.csv':Path('data/review/phase03b_chain_review.csv')}
    if not args.run_only and any(p.exists() for p in outputs.values()): raise FileExistsError('output exists; use --run-only')
    t=time.perf_counter();tracemalloc.start()
    facts=read_csv(source,KnowledgeFact); chains=read_jsonl(chain_path,FactChain); byid={f.fact_id:f for f in facts}
    if len(byid)!=len(facts): raise ValueError('duplicate fact id')
    seen=set(); answers=defaultdict(set)
    for c in chains:
        validate_chain_references(c,facts); path=[byid[x] for x in c.fact_ids]
        if validate_path(path) or c.chain_id!=chain_id(path) or c.relation_path!=[f.relation_id for f in path] or c.chain_id in seen:
            raise ValueError('invalid input chain '+c.chain_id)
        seen.add(c.chain_id)
        ans=c.answer_entity_id or json.dumps(c.answer_literal,sort_keys=True,ensure_ascii=False)
        answers[(c.start_entity_id,tuple(c.relation_path))].add(ans)
    enriched=[]
    for c in chains:
        path=[byid[x] for x in c.fact_ids]
        temporal=classify_chain(path); multi=len(answers[(c.start_entity_id,tuple(c.relation_path))])>1
        semantic,notes=classify(c,multi)
        payload=c.model_dump(); payload.update(temporal_compatibility=temporal['status'],temporal_rule=temporal['rule'],temporal_reason=temporal['reason'],temporal_dependencies=temporal['dependencies'],semantic_status=semantic,semantic_notes=notes,possible_multiple_answers=multi,review_status=('CONFLICTED' if c.conflicting_fact_ids else 'PENDING_REVIEW' if temporal['status']=='NOT_REQUIRED' else 'NEEDS_TEMPORAL_CONTEXT'),qa_eligible=False)
        enriched.append(FactChain.model_validate(payload))
    chosen=sample(enriched); pat={}
    for c in enriched:
        key=' > '.join(c.relation_path)
        item=pat.setdefault(key,{'num_hops':c.num_hops,'chains':0,'start_entities':set(),'answer_entities':set(),'domains':set(),'temporal':Counter(),'semantic':Counter(),'evidence':Counter(),'shortcuts':0,'administrative_only':all(p in {'P17','P131','P150','P36'} for p in c.relation_path)})
        item['chains']+=1; item['start_entities'].add(c.start_entity_id)
        if c.answer_entity_id:item['answer_entities'].add(c.answer_entity_id)
        item['domains'].update(c.domain_labels);item['temporal'][c.temporal_compatibility]+=1;item['semantic'][c.semantic_status]+=1
        item['evidence'].update(c.evidence_statuses);item['shortcuts']+=c.structural_shortcut
    for item in pat.values():
        for key in ('start_entities','answer_entities'):item[key]=len(item[key])
        item['domains']=sorted(item['domains'])
        for key in ('temporal','semantic','evidence'):item[key]=dict(item[key])
    reviews={}
    with review_path.open(encoding='utf-8-sig',newline='') as stream:
        for row in csv.DictReader(stream):reviews[row['fact_id']]=row
    review_rows=[]
    for c in chosen[:25]:
        path=[byid[x] for x in c.fact_ids]; lookup=[reviews.get(f.fact_id,{}) for f in path]
        review_rows.append({'chain_id':c.chain_id,'num_hops':c.num_hops,'fact_ids':json.dumps(c.fact_ids),'entity_path':json.dumps(c.entity_path,ensure_ascii=False),'relation_path':json.dumps(c.relation_path),
            'vietnamese_labels':json.dumps([path[0].subject_vi]+[f.object_vi for f in path],ensure_ascii=False),
            'statement_ids':json.dumps([f.statement_ids or [f.statement_id] for f in path]),
            'wikidata_urls':json.dumps([str(f.source_url) if f.source_url else None for f in path]),
            'wikipedia_revision_urls':json.dumps([r.get('revision_url','') for r in lookup]),
            'evidence_passages':json.dumps([r.get('evidence_passage','') for r in lookup],ensure_ascii=False),
            'temporal_status':c.temporal_compatibility,'temporal_reason':c.temporal_reason,'semantic_status':c.semantic_status,
            'structural_shortcut':c.structural_shortcut,'semantic_shortcut':c.semantic_shortcut_status,
            'ambiguity_notes':json.dumps(c.semantic_notes,ensure_ascii=False),'candidate_status':'PENDING_REVIEW',
            'reviewer':'','reviewed_at':'','decision':'PENDING_REVIEW'})
    stats={'loaded':len(chains),'valid_references':len(enriched),'invalid_references':0,
           'temporal':dict(Counter(c.temporal_compatibility for c in enriched)),'semantic':dict(Counter(c.semantic_status for c in enriched)),
           'structural_shortcuts':sum(c.structural_shortcut for c in enriched),'multiple_observed_answers':sum(c.possible_multiple_answers for c in enriched),
           'administrative_only':sum(all(p in {'P17','P131','P150','P36'} for p in c.relation_path) for c in enriched),
           'human_verified':0,'qa_eligible':0,'pattern_count':len(pat),'source_evidence_statuses':dict(Counter(s for c in enriched for s in c.evidence_statuses))}
    sampling={'seed':42,'algorithm':'seeded shuffle then hop round-robin; caps pattern=3,start=8,hop=25,administrative=30',
              'selected':len(chosen),'by_hop':dict(Counter(str(c.num_hops) for c in chosen)),
              'by_domain_nonexclusive':dict(Counter(d for c in chosen for d in c.domain_labels)),
              'by_pattern':dict(Counter(' > '.join(c.relation_path) for c in chosen)),
              'review_rows':len(review_rows),'review_with_revision':sum(any(json.loads(r['wikipedia_revision_urls'])) for r in review_rows),
              'review_with_passage':sum(any(json.loads(r['evidence_passages'])) for r in review_rows)}
    runid=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S')+'-03b-'+uuid4().hex[:8]
    directory=Path('data/candidates/runs')/runid;directory.mkdir(parents=True,exist_ok=False)
    write_jsonl(directory/'chain_candidates_03b.jsonl',enriched);write_jsonl(directory/'chain_selected_03b.jsonl',chosen)
    for name,data in [('chain_quality_stats.json',stats),('property_patterns.json',pat),('chain_sampling_stats.json',sampling)]:
        (directory/name).write_text(json.dumps(data,ensure_ascii=False,indent=2,sort_keys=True),encoding='utf8')
    with (directory/'phase03b_chain_review.csv').open('x',encoding='utf-8-sig',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(review_rows[0]) if review_rows else ['chain_id']);writer.writeheader();writer.writerows(review_rows)
    elapsed=time.perf_counter()-t;_,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
    manifest={'run_id':runid,'source_run':'20261119T100153-03bc7f32','input_sha256':{str(x):digest(x) for x in (source,chain_path,review_path)},
              'config_sha256':hashlib.sha256(b'seed=42;target=80;pattern=3;start=8;hop=25;admin=30').hexdigest(),
              'seed':42,'python':platform.python_version(),'execution_seconds':elapsed,'peak_tracemalloc_bytes':peak,
              'output_sha256':{name:digest(directory/name) for name in outputs}, 'completed_at':datetime.now(timezone.utc).isoformat()}
    (directory/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
    if not args.run_only:
        for name,path in outputs.items():
            with path.open('xb') as dst:dst.write((directory/name).read_bytes())
    print(json.dumps({'directory':str(directory),'quality':stats,'sampling':sampling,'performance':{'seconds':elapsed,'peak_tracemalloc_bytes':peak}},ensure_ascii=False,indent=2))


if __name__=='__main__':main()
