"""Evidence-first curation on preserved Phase 03B candidate chains."""
import csv,hashlib,json
from collections import Counter,defaultdict
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import unquote,urlparse
from uuid import uuid4
import yaml
from src.evidence import parse_wikipedia_pages
from src.evidence_index import make_index_entry
from src.io_utils import read_csv,read_jsonl
from src.schemas import FactChain,KnowledgeFact
from src.wikidata_client import WikidataClient,WikimediaError


def title_of(f):
    if not f.wikipedia_url: return None
    return unquote(urlparse(str(f.wikipedia_url)).path.removeprefix('/wiki/')).replace('_',' ')


def endpoints(chain,by_subject,cap=50000):
    states=[(chain.start_entity_id,())]; visited=0
    for index,pid in enumerate(chain.relation_path):
        new=[]
        for node,used in states:
            if node is None: continue
            for f in by_subject[node]:
                visited+=1
                if visited>cap: return {'status':'TRUNCATED','count':None,'endpoints':[],'qualifiers':[]}
                if f.relation_id!=pid or f.fact_id in used: continue
                end=f.object_id if f.object_id else json.dumps(f.original_object_value,sort_keys=True,ensure_ascii=False)
                if index<len(chain.relation_path)-1 and f.object_id is None: continue
                new.append((end,used+(f.fact_id,)))
        states=new
    vals=sorted({x for x,_ in states})
    q=[]
    for _,path in states:
        q.append({'fact_ids':path,'qualifiers':[by_id[fid].qualifiers for fid in path]})
    return {'status':'OBSERVED_SOURCE_GRAPH_INCOMPLETE','count':len(vals),'endpoints':vals,'paths_with_qualifiers':q,
            'disambiguation':'UNKNOWN; no source-backed constraint inferred'}


def main():
    global by_id
    source=Path('data/processed/runs/20261119T100153-03bc7f32/facts.csv'); selection=Path('data/candidates/chain_selected_03b.jsonl')
    facts=read_csv(source,KnowledgeFact);by_id={f.fact_id:f for f in facts}; chains=read_jsonl(selection,FactChain)
    used=sorted({fid for c in chains for fid in c.fact_ids}); requested=[by_id[x] for x in used]
    raw_old=Path('data/processed/runs/20261119T101450-02d-c36cbc6a/wikipedia_response.json')
    envelope=json.loads(raw_old.read_text(encoding='utf8'));pages=parse_wikipedia_pages(envelope['response']);timestamps={k:envelope['retrieved_at'] for k in pages}
    reused_titles={title_of(f) for f in requested if title_of(f) and title_of(f) in pages}
    missing=sorted({title_of(f) for f in requested if title_of(f) and title_of(f) not in pages})
    runid=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S')+'-03c-'+uuid4().hex[:8]
    directory=Path('data/processed/runs')/runid; directory.mkdir(parents=True,exist_ok=False)
    cfg=yaml.safe_load(Path('configs/config.yaml').read_text(encoding='utf8'))['collection']
    client=WikidataClient(cfg['user_agent'],cfg['contact'],cfg['request_timeout_seconds'],cfg['max_retries'],cfg['request_delay_seconds'])
    errors=[]
    if missing:
        params={'action':'query','format':'json','formatversion':'2','prop':'info|revisions','inprop':'url','rvprop':'ids|timestamp|content','rvslots':'main','titles':'|'.join(missing[:50])}
        try:
            response=client.get_json('https://vi.wikipedia.org/w/api.php',params); stamp=datetime.now(timezone.utc).isoformat()
            (directory/'wikipedia_response.json').write_text(json.dumps({'endpoint':'https://vi.wikipedia.org/w/api.php','params':params,'retrieved_at':stamp,'response':response},ensure_ascii=False,indent=2),encoding='utf8')
            obtained=parse_wikipedia_pages(response);pages.update(obtained);timestamps.update({k:stamp for k in obtained})
        except (WikimediaError,ValueError) as exc: errors.append(str(exc))
    index=[make_index_entry(f,pages.get(title_of(f)),timestamps.get(title_of(f))) for f in requested]
    for item in index: item['evidence_id']=item['fact_id']+'|'+str(item['source_revision_id'] or 'none')
    mapping={x['fact_id']:x for x in index}
    (directory/'evidence_index.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False,sort_keys=True)+'\n' for x in index),encoding='utf8')
    subject=defaultdict(list)
    for f in facts: subject[f.subject_id].append(f)
    analysis=[]
    for c in chains:
        evidence=[mapping[x] for x in c.fact_ids]; support=sum(x['evidence_status']=='RELATION_SUPPORT_CANDIDATE' for x in evidence)
        ep=endpoints(c,subject)
        if support==len(evidence): coverage='FULL_CANDIDATE'
        elif support: coverage='PARTIAL_CANDIDATE'
        else: coverage='NO_RELATION_CANDIDATE'
        rule='AUTHOR_LIFE_EVENT' if tuple(c.relation_path) in {('P50','P19'),('P50','P569'),('P50','P20'),('P50','P570')} else 'ADMIN_MULTIANSWER' if tuple(c.relation_path[:2]) in {('P131','P150'),('P150','P131'),('P131','P17')} else 'UNKNOWN'
        analysis.append({'chain_id':c.chain_id,'fact_ids':c.fact_ids,'entity_path':c.entity_path,'relation_path':c.relation_path,
                         'coverage':coverage,'composition_rule_id':rule,'semantic_class':c.semantic_status,
                         'composition_reason':'possible composition; not factual verification' if rule=='AUTHOR_LIFE_EVENT' else 'multiple endpoints or context may matter; expert review',
                         'ambiguity_status':'MULTIPLE_OBSERVED' if ep['count'] and ep['count']>1 else 'UNKNOWN',
                         'shortcut_status':c.semantic_shortcut_status,'answer_cardinality_status':ep,'human_review_required':True,
                         'temporal_status':c.temporal_compatibility,'individual_temporal_classes':[by_id[x].temporal_class for x in c.fact_ids]})
    (directory/'chain_analysis.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False,sort_keys=True)+'\n' for x in analysis),encoding='utf8')
    # Strict pilot: complete candidate evidence, 2-3 hops, known non-overlap rule,
    # a single observed endpoint, and no conflicting facts. Candidate is not approved.
    ready=[a for a in analysis if a['coverage']=='FULL_CANDIDATE' and len(a['fact_ids']) in (2,3) and a['composition_rule_id']=='AUTHOR_LIFE_EVENT' and a['answer_cardinality_status']['count']==1 and all(by_id[x].temporal_class!='CONFLICTED' for x in a['fact_ids'])][:20]
    chain_fields=['chain_id','fact_ids','entity_path','relation_path','intermediate_answers','answer','evidence_references','semantic_explanation','temporal_explanation','ambiguity_flags','review_status']
    with (directory/'phase03c_chain_review.csv').open('x',encoding='utf-8-sig',newline='') as stream:
        w=csv.DictWriter(stream,fieldnames=chain_fields);w.writeheader()
        for a in ready:
            c=next(c for c in chains if c.chain_id==a['chain_id'])
            w.writerow({'chain_id':c.chain_id,'fact_ids':json.dumps(c.fact_ids),'entity_path':json.dumps(c.entity_path,ensure_ascii=False),'relation_path':json.dumps(c.relation_path),
                'intermediate_answers':json.dumps(c.entity_path[1:-1],ensure_ascii=False),'answer':json.dumps(c.answer_entity_id or c.answer_literal,ensure_ascii=False),
                'evidence_references':json.dumps([mapping[f]['evidence_id'] for f in c.fact_ids]),'semantic_explanation':a['composition_reason'],
                'temporal_explanation':c.temporal_reason,'ambiguity_flags':a['ambiguity_status'],'review_status':'PENDING_REVIEW'})
    with (directory/'phase03c_fact_review.csv').open('x',encoding='utf-8-sig',newline='') as stream:
        cols=['fact_id','statement_id','evidence_id','source_url','source_revision_id','evidence_status','reviewer_id','decision','reviewed_at','rationale']
        w=csv.DictWriter(stream,fieldnames=cols);w.writeheader()
        for item in index:w.writerow({**{k:item.get(k) for k in cols},'decision':'PENDING_REVIEW'})
    stats={'selected_chains':len(chains),'distinct_facts':len(index),'facts_with_revision':sum(bool(x['source_revision_id']) for x in index),
           'evidence_status':dict(Counter(x['evidence_status'] for x in index)),
           'chain_coverage':dict(Counter(x['coverage'] for x in analysis)),
           'composition_rule_counts':dict(Counter(x['composition_rule_id'] for x in analysis)),
           'multiple_observed_full_graph':sum(x['answer_cardinality_status']['count'] is not None and x['answer_cardinality_status']['count']>1 for x in analysis),
           'temporal_status':dict(Counter(x['temporal_status'] for x in analysis)),
           'review_ready_candidates':len(ready),'approved_facts':0,'approved_chains':0,'qa_eligible':0,
           'reused_phase02d_pages':len(reused_titles),'request_errors':errors,
           'scope':'source graph is incomplete; name/infobox matches are not human verification'}
    (directory/'phase03c_quality_stats.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf8')
    names=['evidence_index.jsonl','chain_analysis.jsonl','phase03c_quality_stats.json','phase03c_chain_review.csv','phase03c_fact_review.csv']
    manifest={'run_id':runid,'source_hashes':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,selection,raw_old)},
              'output_hashes':{n:hashlib.sha256((directory/n).read_bytes()).hexdigest() for n in names},'completed_at':datetime.now(timezone.utc).isoformat()}
    (directory/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
    targets=[Path('data/processed/evidence_index.jsonl'),Path('data/processed/chain_analysis_03c.jsonl'),Path('data/processed/phase03c_quality_stats.json'),Path('data/review/phase03c_chain_review.csv'),Path('data/review/phase03c_fact_review.csv')]
    if any(p.exists() for p in targets): raise FileExistsError('refusing to overwrite review or research data')
    for name,dst in zip(names,targets):
        with dst.open('xb') as out:out.write((directory/name).read_bytes())
    print(json.dumps({'run':str(directory),**stats},ensure_ascii=False,indent=2))


if __name__=='__main__':main()
