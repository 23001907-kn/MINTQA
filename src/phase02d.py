"""Phase 02D: reproducible sampling and bounded Wikipedia review preparation."""
import argparse
from collections import Counter
import csv
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
from urllib.parse import unquote,urlparse
from uuid import uuid4
from src.balanced import stratified
from src.connectivity import connectivity
from src.graph_patterns import property_sequences
from src.evidence import parse_wikipedia_pages,find_ambiguous_mention
from src.io_utils import read_csv,write_csv
from src.schemas import KnowledgeFact
from src.wikidata_client import WikidataClient, WikimediaError

SOURCE=Path('data/processed/runs/20261119T100153-03bc7f32/facts.csv')


def run(live):
    facts=read_csv(SOURCE,KnowledgeFact)
    subset=stratified(facts,target=40,max_subject=4,seed=42)
    review=stratified(subset,target=10,max_subject=3,seed=43)
    runid=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S')+'-02d-'+uuid4().hex[:8]
    directory=Path('data/processed/runs')/runid
    directory.mkdir(parents=True,exist_ok=False)
    write_csv(directory/'balanced_candidates.csv',subset,KnowledgeFact)
    titles=sorted({unquote(urlparse(str(f.wikipedia_url)).path.removeprefix('/wiki/')).replace('_',' ') for f in review if f.wikipedia_url})
    pages={}; errors=[]
    if live and titles:
        endpoint='https://vi.wikipedia.org/w/api.php'
        params={'action':'query','format':'json','formatversion':'2','prop':'info|revisions', 'inprop':'url', 'rvprop':'ids|timestamp|content','rvslots':'main','titles':'|'.join(titles)}
        client=WikidataClient('MINTQA-Research/0.1','https://github.com/23001907-kn',timeout=30,max_retries=3,delay=2)
        try:
            raw=client.get_json(endpoint,params)
            (directory/'wikipedia_response.json').write_text(json.dumps({'endpoint':endpoint,'params':params,'retrieved_at':datetime.now(timezone.utc).isoformat(),'response':raw},ensure_ascii=False,indent=2),encoding='utf8')
            pages=parse_wikipedia_pages(raw)
        except (WikimediaError,ValueError) as exc:
            errors.append(str(exc))
    fields=['fact_id','statement_id','domain','domain_assignment_method','subject','relation','object','source_url','revision_url','page_id','revision_id','source_timestamp','evidence_passage','evidence_location','retrieval_method','evidence_status','temporal_status','factual_review','language_review','reviewer','reviewed_at','reviewer_notes','final_decision']
    rows=[]
    for f in review:
        title=unquote(urlparse(str(f.wikipedia_url)).path.removeprefix('/wiki/')).replace('_',' ') if f.wikipedia_url else ''
        page=pages.get(title,{})
        mention=find_ambiguous_mention(page['content'],f.object_vi) if page else {'status':'EVIDENCE_NOT_FOUND','passage':None,'location':None}
        rows.append({'fact_id':f.fact_id,'statement_id':f.statement_id,'domain':f.domain,'domain_assignment_method':'inherited_seed_unverified',
                     'subject':f.subject_vi,'relation':f.relation_vi,'object':f.object_vi,
                     'source_url':page.get('canonical_url') or (str(f.wikipedia_url) if f.wikipedia_url else ''),
                     'revision_url': (page.get('canonical_url','') + '?oldid=' + str(page['revision_id'])) if page.get('canonical_url') and page.get('revision_id') else '',
                     'page_id':page.get('page_id'), 'revision_id':page.get('revision_id'), 'source_timestamp':page.get('revision_timestamp'),
                     'evidence_passage':mention['passage'], 'evidence_location':mention['location'],
                     'retrieval_method':'mediawiki_revision_wikitext' if page else 'not_retrieved', 'evidence_status':mention['status'],
                     'temporal_status':f.temporal_class,'factual_review':'PENDING_REVIEW','language_review':'PENDING_REVIEW',
                     'reviewer':'','reviewed_at':'','reviewer_notes':'','final_decision':'PENDING_REVIEW'})
    with (directory/'phase02d_review.csv').open('x',encoding='utf-8-sig',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=fields); writer.writeheader(); writer.writerows(rows)
    graph={'all_structural_candidates':connectivity(facts),
           'temporally_interpretable_candidates':connectivity([]),
           'evidence_located_candidates':connectivity([]),
           'human_approved_facts':connectivity([]),
           'dominant_property_sequences_topology_only':property_sequences(facts),
           'note':'No evidence passages have been verified as relation support; temporal interpretation is not completed. Empty groups are conservative, not proof of absence.'}
    (directory/'graph_readiness.json').write_text(json.dumps(graph,ensure_ascii=False,indent=2),encoding='utf8')
    stats={'source_run':'20261119T100153-03bc7f32','source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
           'sampling':{'seed':42,'target_per_domain':40,'max_per_subject':4,'domain_method':'inherited seed, unreviewed; not a verified classification'},
           'baseline_count':len(facts),'subset_count':len(subset),'subset_domains':dict(Counter(f.domain for f in subset)),
           'subset_properties':dict(Counter(f.relation_id for f in subset)), 'review_sampling':{'seed':43,'target_per_domain':10,'max_per_subject':3},'review_count':len(rows),
           'review_domains':dict(Counter(r['domain'] for r in rows)),'evidence_status':dict(Counter(r['evidence_status'] for r in rows)),
           'revision_available':sum(bool(r['revision_id']) for r in rows),'human_approved':0,'errors':errors}
    (directory/'stats.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf8')
    manifest={'run_id':runid,'completed_at':datetime.now(timezone.utc).isoformat(),'source_sha256':stats['source_sha256'],
              'outputs':['balanced_candidates.csv','phase02d_review.csv','graph_readiness.json','stats.json'],
              'evidence_retrieval_errors':errors,'caution':'Manifest indicates artifact generation, not research approval.'}
    (directory/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps({'directory':str(directory),**stats},ensure_ascii=False,indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--live',action='store_true'); args=p.parse_args(); run(args.live)
