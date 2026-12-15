import json,pathlib,hashlib,collections,re,os
P=pathlib.Path(__file__).resolve().parent;B=P.parent/'week5_requirements_closure_20261212'
def read(p):return [json.loads(x) for x in p.read_text(encoding='utf8').splitlines() if x.strip()]
a=read(P/'sample_reviews_updated.jsonl');b=read(B/'sample_reviews_updated.jsonl')
assert len(a)==77 and [(x['source_id'],x['fact_id']) for x in a]==[(x['source_id'],x['fact_id']) for x in b]
assert collections.Counter(x['verdict'] for x in a)=={'PASS':3,'UNVERIFIED':74}
assert sum(x['conditions']['C5'].get('review_status')=='PENDING_TEACHER_DECISION' for x in a)==5
f=read(P/'candidate_facts_20_fields.jsonl');z=read(P/'source1_new_updated.jsonl')
assert len(f)==11722 and len({x['fact_id'] for x in f})==len(f) and all(len(x)==20 for x in f)
assert len(z)==2 and all(x['fact']['label']=='Updated' and x['fact']['check_result']=='UNVERIFIED' and not x['fact']['in_sample'] for x in z)
assert len(read(P/'popularity_results.jsonl'))==1000
assert hashlib.sha256((P/'popularity_results.jsonl').read_bytes()).digest()==hashlib.sha256((B/'popularity_results.jsonl').read_bytes()).digest()
s=json.loads((P/'summary.json').read_text(encoding='utf8'))
r=next(x for x in s['rows'] if x['source_id']=='1' and x['label']=='Updated')
assert r['raw_available_universe_rows']==2 and r['unique_source_fact_ids']==2 and r['effective_exact_day']==2
assert json.loads((P/'pdf_comparison.json').read_text(encoding='utf8'))['match']
triage=[]
for x in a:
 if x['verdict']=='UNVERIFIED':
  u=[k for k,v in x['conditions'].items() if v['status']=='UNKNOWN']
  triage.append({'fact_id':x['fact_id'],'source_id':x['source_id'],'unknown_conditions':u,'unknown_count':len(u),'pending_teacher':x['conditions']['C5'].get('review_status')=='PENDING_TEACHER_DECISION','prior_evidence':str(B/'sample_reviews_updated.jsonl'),'resolution':'UNVERIFIED; no independent full review in this pass'})
triage.sort(key=lambda x:(x['unknown_count'],x['source_id'],x['fact_id']))
(P/'sample_triage.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in triage),encoding='utf8')
coverage=json.loads(pathlib.Path('data/week5/evidence_closure_20261211/source1_resolutions_coverage.json').read_text(encoding='utf8'))
assert len(coverage)==34 and len({x['resolution'] for x in coverage})==34
for x in coverage:
 x['fully_audited_this_pass']=False
 x['partial_new_review']='Signed PDF unchanged-list and article 2 only' if x['resolution'] in ('1655','1681') else 'not independently read in this pass'
(P/'resolution_coverage.json').write_text(json.dumps(coverage,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
html=(P/'viwiki_history_index.html').read_text(encoding='utf8')
items=re.findall(r'href="(viwiki-[^"]+\.xml\.bz2)"[^\n]*?\s(\d+)\s*(?:\r?\n|$)',html)
sums=(P/'viwiki_history_SHA256SUMS').read_text(encoding='utf8').splitlines()
assert len(items)==46 and len(sums)==46
meta={'url':'https://dumps.wikimedia.org/other/mediawiki_content_history/viwiki/2026-11-01/xml/bzip2/','sha256sums_url':'https://dumps.wikimedia.org/other/mediawiki_content_history/viwiki/2026-11-01/xml/bzip2/SHA256SUMS','file_count':len(items),'compressed_bytes':sum(int(z) for _,z in items),'free_bytes_observed':23705055232,'sum_file_sha256':hashlib.sha256((P/'viwiki_history_SHA256SUMS').read_bytes()).hexdigest(),'limitations':'History export is not a snapshot at T1; current directory index lists compressed bytes, not extraction/processing resources; deleted/missing revisions require separate evaluation. No download performed.'}
assert meta['compressed_bytes']==26200633632
(P/'history_metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print('PASS fixed sample, 2 provisional Updated, unchanged popularity, 20 fields, 34 coverage entries, 46-file metadata, PDF')
