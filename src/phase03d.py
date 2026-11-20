"""Evidence-first pilot recovery using saved revisions and bounded retrieval."""
import argparse,csv,hashlib,json
from collections import Counter,defaultdict
from datetime import datetime,timezone
from pathlib import Path
from uuid import uuid4
import yaml
from src.evidence import parse_wikipedia_pages
from src.relation_evidence import extract_relation
from src.io_utils import read_csv,read_jsonl
from src.schemas import KnowledgeFact,FactChain,validate_chain_references
from src.phase03c import title_of
from src.wikidata_client import WikidataClient,WikimediaError


def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def observed_endpoints(chain, facts, max_expansions=50000):
    adjacency=defaultdict(list)
    for f in facts: adjacency[f.subject_id].append(f)
    states=[(chain.start_entity_id, (chain.start_entity_id,), ())]
    expansions=0
    for step, relation in enumerate(chain.relation_path):
        next_states=[]
        for node, visited, ids in states:
            for f in adjacency.get(node,[]):
                expansions += 1
                if expansions>max_expansions:
                    return {'status':'TRUNCATED','endpoints':[], 'qualifiers':[]}
                if f.relation_id!=relation or f.fact_id in ids: continue
                if f.object_id is None:
                    if step != len(chain.relation_path)-1: continue
                    endpoint=json.dumps(f.original_object_value,sort_keys=True,ensure_ascii=False)
                else:
                    endpoint=f.object_id
                    if endpoint in visited: continue
                next_states.append((endpoint,visited+(endpoint,),ids+(f.fact_id,)))
        states=next_states
    by_id={f.fact_id:f for f in facts}
    return {'status':'INCOMPLETE_SOURCE_GRAPH','endpoints':sorted({state[0] for state in states}),
            'qualifiers':[{'fact_ids':list(ids),'qualifiers':[by_id[x].qualifiers for x in ids]} for _,_,ids in states]}


def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--run-only',action='store_true');args=parser.parse_args()
    fact_path=Path('data/processed/runs/20261119T100153-03bc7f32/facts.csv');chain_path=Path('data/candidates/chain_candidates_03b.jsonl')
    caches=[Path('data/processed/runs/20261119T101450-02d-c36cbc6a/wikipedia_response.json'),Path('data/processed/runs/20261119T163234-03c-65cb849c/wikipedia_response.json'),Path('data/processed/runs/20261119T164353-03d-d7b0cdda/wikipedia_response.json')]
    targets={'evidence_index_03d.jsonl':Path('data/processed/evidence_index_03d.jsonl'),'evidence_coverage_03d.json':Path('data/processed/evidence_coverage_03d.json'),'chain_quality_03d.json':Path('data/processed/chain_quality_03d.json'),'evidence_first_chains.jsonl':Path('data/candidates/evidence_first_chains.jsonl'),'phase03d_fact_review.csv':Path('data/review/phase03d_fact_review.csv'),'phase03d_chain_review.csv':Path('data/review/phase03d_chain_review.csv')}
    if not args.run_only and any(p.exists() for p in targets.values()):raise FileExistsError('output exists; refusing to overwrite')
    facts=read_csv(fact_path,KnowledgeFact);by_id={f.fact_id:f for f in facts};chains=read_jsonl(chain_path,FactChain)
    pages={};times={}
    for file in caches:
        env=json.loads(file.read_text(encoding='utf8'));found=parse_wikipedia_pages(env['response']);pages.update(found);times.update({k:env['retrieved_at'] for k in found})
    missing=sorted({title_of(f) for f in facts if title_of(f) and title_of(f) not in pages})
    runid=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S')+'-03d-'+uuid4().hex[:8]; run=Path('data/processed/runs')/runid;run.mkdir(parents=True,exist_ok=False)
    errors=[]; cfg=yaml.safe_load(Path('configs/config.yaml').read_text(encoding='utf8'))['collection']
    if missing:
        params={'action':'query','format':'json','formatversion':'2','prop':'info|revisions','inprop':'url','rvprop':'ids|timestamp|content','rvslots':'main','titles':'|'.join(missing[:50])}
        try:
            client=WikidataClient(cfg['user_agent'],cfg['contact'],cfg['request_timeout_seconds'],cfg['max_retries'],cfg['request_delay_seconds'])
            data=client.get_json('https://vi.wikipedia.org/w/api.php',params);now=datetime.now(timezone.utc).isoformat()
            (run/'wikipedia_response.json').write_text(json.dumps({'endpoint':'https://vi.wikipedia.org/w/api.php','params':params,'retrieved_at':now,'response':data},ensure_ascii=False,indent=2),encoding='utf8')
            found=parse_wikipedia_pages(data);pages.update(found);times.update({k:now for k in found})
        except (WikimediaError,ValueError) as e: errors.append(str(e))
    evidence=[]
    for f in sorted(facts,key=lambda x:x.fact_id):
        e=extract_relation(f,pages.get(title_of(f)),times.get(title_of(f)));e['evidence_id']=e['fact_id']+'|'+str(e['source_revision_id'] or 'none');evidence.append(e)
    by_e={e['fact_id']:e for e in evidence}
    (run/'evidence_index_03d.jsonl').write_text(''.join(json.dumps(e,ensure_ascii=False,sort_keys=True)+'\n' for e in evidence),encoding='utf8')
    # Two- and three-hop paths anchored on candidate relation support; preserve partial paths.
    paths=[]
    no_candidate=0
    for c in chains:
        if c.num_hops not in (2,3):continue
        validate_chain_references(c,facts)
        ev=[by_e[x] for x in c.fact_ids]; support=sum(x['evidence_status']=='RELATION_SUPPORT_CANDIDATE' for x in ev)
        if not support:
            no_candidate+=1
            continue
        warnings=[w for x in ev for w in x.get('warnings',[])]
        if support<len(ev): status='NEEDS_EVIDENCE'
        elif c.conflicting_fact_ids or warnings or c.possible_multiple_answers or c.temporal_compatibility=='UNKNOWN' or c.semantic_status!='SEMANTICALLY_PLAUSIBLE': status='NEEDS_SEMANTIC_REVIEW'
        else:status='READY_FOR_FACT_REVIEW'
        paths.append({'chain_id':c.chain_id,'fact_ids':c.fact_ids,'entity_path':c.entity_path,'relation_path':c.relation_path,
                      'evidence_ids':[x['evidence_id'] for x in ev],'fact_evidence_statuses':[x['evidence_status'] for x in ev],
                      'review_category':status,'temporal_status':c.temporal_compatibility,'temporal_reason':c.temporal_reason,
                      'semantic_status':c.semantic_status,'semantic_notes':c.semantic_notes,'potential_conflicts':warnings,
                      'answer_uniqueness':'UNKNOWN; source graph and evidence are incomplete', 'observed_alternatives':observed_endpoints(c,facts), 'qa_eligible':False})
    paths.sort(key=lambda p:(p['review_category']!='READY_FOR_FACT_REVIEW',p['review_category']!='NEEDS_SEMANTIC_REVIEW',-p['fact_evidence_statuses'].count('RELATION_SUPPORT_CANDIDATE'),p['chain_id']))
    (run/'evidence_first_chains.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False,sort_keys=True)+'\n' for x in paths),encoding='utf8')
    review=[];starts=Counter();patterns=Counter()
    for p in paths:
        pattern=tuple(p['relation_path']);start=p['entity_path'][0]
        if starts[start]>=4 or patterns[pattern]>=3:continue
        review.append(p);starts[start]+=1;patterns[pattern]+=1
        if len(review)>=10:break
    with (run/'phase03d_fact_review.csv').open('x',encoding='utf-8-sig',newline='') as stream:
        cols=['fact_id','statement_id','subject_qid','property_pid','object_id_or_literal','source_url','source_revision_id','source_revision_timestamp','evidence_passage','evidence_location','relation_match_type','confidence_or_uncertainty','warnings','review_status','reviewer_id','reviewed_at','decision','rationale']
        w=csv.DictWriter(stream,fieldnames=cols);w.writeheader()
        for e in evidence:
            row={k:e.get(k) for k in cols};row['warnings']=json.dumps(e['warnings'],ensure_ascii=False);row['decision']='PENDING_REVIEW';w.writerow(row)
    with (run/'phase03d_chain_review.csv').open('x',encoding='utf-8-sig',newline='') as stream:
        cols=['chain_id','num_hops','fact_ids','entity_path','relation_path','vietnamese_labels','statement_ids','source_revisions','candidate_evidence','missing_evidence','temporal_analysis','possible_alternative_answers','semantic_explanation','review_category','reviewer_id','reviewed_at','decision','rationale']
        w=csv.DictWriter(stream,fieldnames=cols);w.writeheader()
        for p in review:
            fs=[by_id[x] for x in p['fact_ids']];ev=[by_e[x] for x in p['fact_ids']]
            w.writerow({'chain_id':p['chain_id'],'num_hops':len(fs),'fact_ids':json.dumps(p['fact_ids']),'entity_path':json.dumps(p['entity_path'],ensure_ascii=False),'relation_path':json.dumps(p['relation_path']),
                        'vietnamese_labels':json.dumps([fs[0].subject_vi]+[f.object_vi for f in fs],ensure_ascii=False),'statement_ids':json.dumps([f.statement_id for f in fs]),
                        'source_revisions':json.dumps([e['source_url'] for e in ev]),'candidate_evidence':json.dumps([e['evidence_passage'] for e in ev],ensure_ascii=False),
                        'missing_evidence':json.dumps([e['fact_id'] for e in ev if e['evidence_status']!='RELATION_SUPPORT_CANDIDATE']),
                        'temporal_analysis':p['temporal_status']+': '+str(p['temporal_reason']),'possible_alternative_answers':json.dumps(p['observed_alternatives'],ensure_ascii=False),
                        'semantic_explanation':json.dumps(p['semantic_notes']+p['potential_conflicts'],ensure_ascii=False),'review_category':p['review_category'],'decision':'PENDING_REVIEW'})
    coverage={'facts_investigated':len(facts),'revision_available':sum(bool(e['source_revision_id']) for e in evidence),'evidence_status':dict(Counter(e['evidence_status'] for e in evidence)),
              'chains_considered':len(chains),'evidence_anchored_multihop':len(paths),'chain_categories':dict(Counter(p['review_category'] for p in paths)),
              'no_candidate_coverage_multihop':no_candidate,
              'full_candidate_coverage':sum(all(s=='RELATION_SUPPORT_CANDIDATE' for s in p['fact_evidence_statuses']) for p in paths),
              'partial_candidate_coverage':sum(any(s=='RELATION_SUPPORT_CANDIDATE' for s in p['fact_evidence_statuses']) and not all(s=='RELATION_SUPPORT_CANDIDATE' for s in p['fact_evidence_statuses']) for p in paths),
              'review_prepared':len(review),'human_approved_facts':0,'human_approved_chains':0,'qa_eligible':0,'errors':errors}
    quality={'temporal_status':dict(Counter(p['temporal_status'] for p in paths)),'semantic_status':dict(Counter(p['semantic_status'] for p in paths)),
             'ready_for_fact_review':sum(p['review_category']=='READY_FOR_FACT_REVIEW' for p in paths),
             'warning':'Candidate passages and observed source-graph paths are not verification; review source, conflicting statements and time context.'}
    for name,data in [('evidence_coverage_03d.json',coverage),('chain_quality_03d.json',quality)]: (run/name).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    manifest={'run_id':runid,'inputs':{str(p):digest(p) for p in [fact_path,chain_path,*caches]},'outputs':{name:digest(run/name) for name in targets},'completed_at':datetime.now(timezone.utc).isoformat()}
    (run/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
    for name,dest in ([] if args.run_only else targets.items()):
        with dest.open('xb') as out:out.write((run/name).read_bytes())
    print(json.dumps({'run':str(run),'coverage':coverage,'quality':quality},ensure_ascii=False,indent=2))


if __name__=='__main__':main()
