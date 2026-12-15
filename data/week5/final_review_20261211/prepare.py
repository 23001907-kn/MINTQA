import collections,hashlib,json,pathlib,shutil
P=pathlib.Path('data/week5/final_review_20261211');S=pathlib.Path('data/week5/submission_qa_20261211')
def read(n):
 with (S/n).open(encoding='utf8') as f:return [json.loads(x) for x in f if x.strip()]
def dump(n,x):(P/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
rows=read('candidate_facts.jsonl');changes=[];reviews=[]
oldwd=json.loads(pathlib.Path('data/week5/recovery_20261211/wikidata_t1_responses.json').read_text(encoding='utf8'));wd={}
for v in oldwd:
 try:
  r=v['response']['query']['pages'][0]['revisions'][0];wd[v['qid']]={'revision_id':r['revid'],'timestamp':r['timestamp'],'url':v['url'],'response_file':'data/week5/recovery_20261211/wikidata_t1_responses.json'}
 except (KeyError,IndexError):pass
for x in rows:
 if x['source_ids']==['2'] and x.get('effective_date_basis',{}).get('kind')=='legal_effective_date':
  changes.append({'fact_id':x['fact_id'],'field':'effective_date','old':x['effective_date'],'new':None,'reason':'Document effective date does not by itself resolve fact relation effective date; sample C2 records explicitly unresolved.'})
  x['effective_date']=None;x['effective_date_missing_reason']='relation-level effective date unresolved; legal document date retained in effective_date_basis'
 for sid,v in x.get('checks_by_source',{}).items():
  cond=v.get('conditions',{});condition={}
  for k in ['C1','C2','C3','C4','C5']:
   z=cond.get(k,v.get(k))
   if isinstance(z,dict):status=z.get('status','UNVERIFIED');e=z
   else:status=z or 'UNVERIFIED';e=(v.get('condition_evidence') or {}).get(k)
   condition[k]={'status':status,'evidence':e}
  missing=[k for k in condition if condition[k]['status'] not in ('PASS','N/A')]
  reviews.append({'source_id':sid,'fact_id':x['fact_id'],'label':x['label'],'subject_qid':x.get('subject_qid'),'object_qid':x.get('object_qid'),'subject_temp_id':x.get('original_fact',{}).get('subject_temp_id'),'object_temp_id':x.get('original_fact',{}).get('object_temp_id'),'conditions':condition,'source_verdict_record':v,'new_t1_revision_evidence':wd.get(x.get('subject_qid')),'missing_conditions':missing,'next_actions':{'C1':'Verify original source and relation semantics','C2':'Verify relation date, matching property and T1 historical statement','C3':'Verify same subject, one-valued old/new at T1/T2 and intermediate values','C4':'Verify entity identities and QIDs or typed literal','C5':'Validate natural question with exactly one answer'},'verdict':v.get('verdict')})
with (P/'candidate_facts.jsonl').open('x',encoding='utf8') as f:
 for x in rows:f.write(json.dumps(x,ensure_ascii=False,sort_keys=True)+'\n')
with (P/'sample_reviews.jsonl').open('x',encoding='utf8') as f:
 for x in reviews:f.write(json.dumps(x,ensure_ascii=False,sort_keys=True)+'\n')
dump('date_change_log.json',changes)
with (S/'popularity_results.jsonl').open('rb') as src,(P/'popularity_results.jsonl').open('xb') as dst:shutil.copyfileobj(src,dst)
for n in ['source1_legal_date_audit.json','source2_source3_date_audit.json','benchmark_gaps.json','bot_summary.json','spearman_before.json','spearman_after.json','network_probes.json']:
 with (S/n).open('rb') as a,(P/n).open('xb') as b:shutil.copyfileobj(a,b)
print('facts',len(rows),'review attributions',len(reviews),'dates cleared',len(changes))