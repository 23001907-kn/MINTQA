"""Bounded source-first pilot; creates review materials, never approvals."""
import argparse,csv,hashlib,json,time
from datetime import datetime,timezone
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.robotparser import RobotFileParser
from uuid import uuid4
import yaml
from src.source_first import extract_birth,text_blocks,native_id
from src.io_utils import read_csv
from src.schemas import KnowledgeFact


def now(): return datetime.now(timezone.utc).isoformat()
def sha(b): return hashlib.sha256(b).hexdigest()


def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--offline-source'); parser.add_argument('--run-only',action='store_true'); args=parser.parse_args()
    config=Path('configs/sources_03e.yaml'); registry=yaml.safe_load(config.read_text(encoding='utf8'))['source_registry']
    cfg=yaml.safe_load(Path('configs/config.yaml').read_text(encoding='utf8'))['collection']
    agent=cfg['user_agent']+' ('+cfg['contact']+')';url=registry['ministry_culture']['url']
    targets={'source_first_facts.jsonl':Path('data/candidates/source_first_facts.jsonl'),'source_first_chains.jsonl':Path('data/candidates/source_first_chains.jsonl'),
        'phase03e_fact_review.csv':Path('data/review/phase03e_fact_review.csv'),'phase03e_chain_review.csv':Path('data/review/phase03e_chain_review.csv'),
        'contradiction_review.csv':Path('data/review/contradiction_review.csv'),'source_coverage_03e.json':Path('data/processed/source_coverage_03e.json'),'phase03e_quality_stats.json':Path('data/processed/phase03e_quality_stats.json')}
    if not args.run_only and any(p.exists() for p in targets.values()):raise FileExistsError('research or review output exists')
    runid=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S')+'-03e-'+uuid4().hex[:8];run=Path('data/processed/runs')/runid;run.mkdir(parents=True,exist_ok=False)
    robots_url='https://bvhttdl.gov.vn/robots.txt'
    if args.offline_source:
        old=Path(args.offline_source); body=(old/'ministry_source.html').read_bytes(); robot_bytes=(old/'robots.txt').read_bytes()
        previous=json.loads((old/'source_metadata.json').read_text(encoding='utf8')); fetched=previous['retrieved_at'];ctype=previous['content_type']
    else:
        with urlopen(Request(robots_url,headers={'User-Agent':agent}),timeout=30) as res:robot_bytes=res.read()
        robot=RobotFileParser();robot.parse(robot_bytes.decode('utf8').splitlines())
        if not robot.can_fetch(agent,url):raise PermissionError('source robots.txt disallows retrieval')
        time.sleep(2)
        with urlopen(Request(url,headers={'User-Agent':agent}),timeout=30) as res:body=res.read();ctype=res.headers.get('Content-Type')
        fetched=now()
    source_hash=sha(body);blocks=text_blocks(body.decode('utf8'))
    hits=extract_birth(blocks,'Nguy\u1ec5n Du')
    if len(hits)!=1:raise ValueError('Expected exactly one explicit Ministry birth passage; manual investigation required')
    hit=hits[0]; (run/'ministry_source.html').write_bytes(body); (run/'robots.txt').write_bytes(robot_bytes)
    meta={'url':url,'publisher':registry['ministry_culture']['publisher'],'retrieved_at':fetched,'content_type':ctype,'sha256':source_hash,'robots_sha256':sha(robot_bytes),'location':hit['location'],'license_access':registry['ministry_culture']['license_access']}
    (run/'source_metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf8')
    idx=[json.loads(line) for line in Path('data/processed/evidence_index_03d.jsonl').read_text(encoding='utf8').splitlines()]
    author=next(e for e in idx if e['subject_qid']=='Q1301168' and e['property_pid']=='P50' and e['object_id_or_literal']=='Q313322')
    if author['evidence_status']!='RELATION_SUPPORT_CANDIDATE':raise ValueError('author candidate evidence missing')
    fid1=native_id(author['source_content_hash'],'Q1301168','P50','Q313322')
    fid2=native_id(source_hash,'Q313322','P19',hit['object_text'])
    claims=[{'source_claim_id':fid1,'subject_id':'Q1301168','relation_id':'P50','object_id':'Q313322','object_text':'Nguy\u1ec5n Du',
             'original_source_text':author['evidence_passage'],'source_url':author['source_url'],'revision_id':author['source_revision_id'],
             'source_content_hash':author['source_content_hash'],'retrieved_at':author['retrieved_at'],'source_location':author['evidence_location'],
             'wikidata_statement_id':author['statement_id'],'entity_linking_status':'HUMAN_REVIEW_PENDING','fact_status':'EVIDENCE_CANDIDATE','human_decision':'PENDING_REVIEW'},
            {'source_claim_id':fid2,'subject_id':'Q313322','relation_id':'P19','object_id':None,'object_text':hit['object_text'],
             'original_source_text':hit['evidence_passage'],'source_url':url,'revision_id':None,'source_content_hash':source_hash,
             'retrieved_at':fetched,'source_location':hit['location'],'wikidata_statement_id':None,
             'entity_linking_status':'ENTITY_LINKING_PENDING','fact_status':'CONTRADICTORY_EVIDENCE','human_decision':'PENDING_REVIEW'}]
    for f in claims:
        f['subject_vi']='Truy\u1ec7n Ki\u1ec1u' if f['subject_id']=='Q1301168' else 'Nguy\u1ec5n Du'
        f['relation_vi']='t\u00e1c gi\u1ea3' if f['relation_id']=='P50' else 'n\u01a1i sinh'
        f['object_vi']=f['object_text']; f['evidence_status']='NEEDS_HUMAN_REVIEW'; f['temporal_context']='historical context and source interpretation require review'
        if f['source_claim_id'].startswith('fact_'):raise ValueError('source-native ID must be distinct')
    chain={'chain_id':'sourcechain_'+sha(json.dumps([fid1,fid2],separators=(',',':')).encode()),'fact_ids':[fid1,fid2],
           'entity_path':['Q1301168','Q313322',None],'relation_path':['P50','P19'],'answer_text':hit['object_text'],
           'answer_entity_linking':'ENTITY_LINKING_PENDING','review_status':'REVIEWABLE','gold_eligible':False,
           'temporal_interpretation':'Authorship and birthplace need not overlap; historical place identity requires review.',
           'semantic_interpretation':'Work to author to birthplace; fact and composition approval required.',
           'alternative_endpoint':'Q33351 is the existing unresolved Wikidata P19 claim; no uniqueness is asserted.',
           'contradiction_warning':'Ministry birthplace and existing Wikidata/Wikipedia candidate differ; human adjudication required.'}
    chain['ordered_facts']=[{'subject':f['subject_vi'],'relation':f['relation_vi'],'object':f['object_vi']} for f in claims]
    chain['source_links']=[f['source_url'] for f in claims]
    chain['evidence_passages']=[f['original_source_text'] for f in claims]
    fact_source=read_csv('data/processed/runs/20261119T100153-03bc7f32/facts.csv',KnowledgeFact)
    disputed=next(f for f in fact_source if f.subject_id=='Q313322' and f.relation_id=='P19' and f.object_id=='Q33351')
    original=next(e for e in idx if e['fact_id']==disputed.fact_id)
    contradiction={'fact_id':disputed.fact_id,'wikidata_statement_id':disputed.statement_id,'original_wikidata_value':'Q33351',
       'source_url':url,'source_retrieved_at':fetched,'source_sha256':source_hash,'source_location':hit['location'],
       'source_excerpt':hit['evidence_passage'],'source_supported_relation':'P19: birthplace in Thang Long, object linking pending',
       'contrasting_wikipedia_revision':original['source_url'],'contrasting_wikipedia_passage':original['evidence_passage'],
       'status':'NEEDS_HUMAN_ADJUDICATION','reviewer_id':'','reviewed_at':'','decision':'PENDING_REVIEW','rationale':''}
    for name,data in [('source_first_facts.jsonl',claims),('source_first_chains.jsonl',[chain])]:
        (run/name).write_text(''.join(json.dumps(x,ensure_ascii=False,sort_keys=True)+'\n' for x in data),encoding='utf8')
    def write_table(name,rows):
        with (run/name).open('x',encoding='utf-8-sig',newline='') as out:
            writer=csv.DictWriter(out,fieldnames=list(rows[0]));writer.writeheader()
            for row in rows:writer.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(list,dict)) else v for k,v in row.items()})
    write_table('phase03e_fact_review.csv',[{**f,'reviewer_id':'','reviewed_at':'','decision':'PENDING_REVIEW','rationale':''} for f in claims])
    write_table('phase03e_chain_review.csv',[{**chain,'reviewer_id':'','reviewed_at':'','decision':'PENDING_REVIEW','rationale':''}])
    write_table('contradiction_review.csv',[contradiction])
    coverage={'documents_inspected':2,'source_derived_claims':2,'concrete_relation_candidates':2,'contradictions_requiring_adjudication':1,
       'entities_linked_candidates':['Q1301168','Q313322'],'entity_linking_pending':1,'human_approved_facts':0,'human_approved_chains':0,'gold_eligible_chains':0}
    quality={'source_first_chains':1,'reviewable_chains':1,'facts_prepared_for_review':2,'meaningful_multihop_candidates':1,
             'limitations':['Terminal place entity not yet linked','Conflicting birthplace needs human adjudication','No real reviewer has decided']}
    for name,data in [('source_coverage_03e.json',coverage),('phase03e_quality_stats.json',quality)]:
        (run/name).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    manifest={'run_id':runid,'input_hashes':{'source_registry':sha(config.read_bytes()),'phase03d_evidence_index':sha(Path('data/processed/evidence_index_03d.jsonl').read_bytes()),'ministry_content':source_hash},
        'outputs':{n:sha((run/n).read_bytes()) for n in targets},'completed_at':now(),'warning':'review materials, not factual or gold approval'}
    (run/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
    for name,path in ([] if args.run_only else targets.items()):
        with path.open('xb') as out:out.write((run/name).read_bytes())
    print(json.dumps({'run':str(run),'source':meta,'claims':claims,'coverage':coverage,'quality':quality},ensure_ascii=True,indent=2))


if __name__=='__main__':main()
