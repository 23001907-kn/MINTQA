import collections,datetime,hashlib,json,math,pathlib,re,unicodedata
BASE=pathlib.Path('data/week5')
PREV=BASE/'evidence_closure_20261211'
P=BASE/'runs/label_verification_20261212'
def readl(p):
 with p.open(encoding='utf8') as f: return [json.loads(x) for x in f if x.strip()]
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for a in iter(lambda:f.read(1048576),b''):h.update(a)
 return h.hexdigest()
def outj(n,x): (P/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def outl(n,rows):
 with (P/n).open('w',encoding='utf8',newline='\n') as f:
  for x in rows: f.write(json.dumps(x,ensure_ascii=False)+'\n')
def norm(x): return ' '.join(unicodedata.normalize('NFC',str(x or '')).casefold().split())
def stripname(x):return re.sub(r'\s*\([^)]*\)','',x or '').strip()
def clause(txt,num):
 m=re.search(r'(?m)^\s*'+str(num)+r'\.\s+',txt)
 if not m:return None
 end=re.search(r'(?m)^\s*(?:'+str(num+1)+r'\.|Điều\s+2\.)\s*',txt[m.end():])
 return txt[m.start():m.end()+end.start() if end else min(len(txt),m.start()+3000)]
def wilson(k,n):
 if not n:return None
 z=1.959963984540054;q=k/n;d=1+z*z/n;c=(q+z*z/(2*n))/d;t=z*math.sqrt(q*(1-q)/n+z*z/(4*n*n))/d
 return [c-t,c+t]
def urls(x):
 if isinstance(x,dict):
  for v in x.values():yield from urls(v)
 elif isinstance(x,list):
  for v in x:yield from urls(v)
 elif isinstance(x,str) and x.startswith(('https://','http://')):yield x
def main():
 reviews=readl(PREV/'sample_reviews.jsonl'); facts={x['fact_id']:x for x in readl(PREV/'candidate_facts.jsonl')}; assert len(reviews)==77
 keys=[(x['source_id'],x['fact_id']) for x in reviews];assert len(set(keys))==77
 cache=json.loads((BASE/'recovery_20261211/wikidata_t1_responses.json').read_text(encoding='utf8'))
 evidence=[];docs=[];logs=[];final=[];pending=[];changes=[];seen_docs=set()
 for q in cache:
  try:
   rev=q['response']['query']['pages'][0]['revisions'][0]; entity=json.loads(rev['slots']['main']['content']); claims=entity['claims'];qid=q['qid']
   for prop in ('P1346','P585','P580','P582','P276'):
    if qid=='Q128426003' or (qid=='Q125704528' and prop=='P1346'):
     evidence.append({'qid':qid,'revision':rev['revid'],'timestamp':rev['timestamp'],'property':prop,'statements':claims.get(prop,[]),'absent_in_this_revision':prop not in claims,'url':'https://www.wikidata.org/w/index.php?oldid='+str(rev['revid']),'source_cache':str(BASE/'recovery_20261211/wikidata_t1_responses.json'),'cache_sha256':sha(BASE/'recovery_20261211/wikidata_t1_responses.json'),'semantic_equivalence':'NOT_AUTOMATICALLY_ESTABLISHED'})
  except (KeyError,IndexError,ValueError,TypeError):pass
 for r in reviews:
  f=facts[r['fact_id']];sid=r['source_id']; now=datetime.datetime.now(datetime.timezone.utc).isoformat(); c={k:dict(v) for k,v in r['conditions'].items()}
  for v in c.values():
   if v['status']=='UNVERIFIED':v['status']='UNKNOWN'
  check={'fact_id':r['fact_id'],'source_id':sid,'checked_at_utc':now,'verifier':'Codex agent','operation':'inspect_prior_review_and_candidate','result':'inspected','human_verified':False}
  doc={'fact_id':r['fact_id'],'source_id':sid,'doc_url':f.get('doc_url'),'document_path':None,'article':None,'clause':None,'source_excerpt':None,'inspection':'not_read_in_this_run','validation':'not_inferred'}
  if sid in ('1','2') and r['verdict']=='UNVERIFIED':
   a=re.search(r'(?:S1-)?(16\d\d)(?:-1)?-(\d+)',r['fact_id']) if sid=='1' else re.search(r'S2-(\d+)-part-',r['fact_id'])
   if a:
    num=int(a.group(2) if sid=='1' else a.group(1));path=BASE/'source1'/f'{a.group(1)}.txt' if sid=='1' else BASE/'source2/202_2025_QH15.txt'
    if path.exists():
     txt=path.read_text(encoding='utf8'); ch=clause(txt,num); subj=stripname(f['subject']);obj=stripname(f['object'])
     doc.update(document_path=str(path),document_sha256=sha(path),article=1,clause=num,source_excerpt=ch,inspection='local_official_text_clause_read' if ch else 'clause_not_found',subject_text_match=(norm(subj) in norm(ch)) if ch else None,object_text_match=(norm(obj) in norm(ch)) if ch and f['relation']=='hình thành từ' else None,validation='literal name match is not identity or semantic verification')
     check['operation']='read_official_text_clause_and_compare_names';check['result']=doc['inspection'];seen_docs.add(str(path))
  else:
   check['result']='prior review and evidence references examined; no new source independently retrieved'
  docs.append(doc);logs.append(check)
  miss=[{'condition':k,'evidence':c[k].get('evidence'),'next_action':r.get('next_actions',{}).get(k)} for k in c if c[k]['status']=='UNKNOWN']
  record={'fact_id':r['fact_id'],'source_id':sid,'label':r['label'],'subject':f.get('subject'),'relation':f.get('relation'),'object':f.get('object'),'old_value':f.get('old_value'),'effective_date':f.get('effective_date'),'conditions':c,'verdict':r['verdict'],'previous_verdict':r['verdict'],'evidence_urls':sorted(set(urls(r))|set(urls(doc))),'verification_method':check['operation'],'verification_timestamp_utc':now,'verifier_identity':'Codex agent','human_verified':False,'missing_evidence':miss,'fail_reason':None,'limitations':'Nguồn text lưu trước cần đối chiếu PDF ký số; so khớp chuỗi không chứng minh danh tính hoặc vắng statement.'}
  if r['verdict']=='PASS':record['limitations']='PASS kế thừa kết quả trước; không thay đổi khi chưa có chứng cứ phản bác.'
  final.append(record)
  if r['verdict']=='UNVERIFIED':pending.append(record)
  temp=P/'checkpoint.tmp';temp.write_text(json.dumps({'processed':len(final),'last_fact':r['fact_id'],'last_source':sid},ensure_ascii=False),encoding='utf8');temp.replace(P/'checkpoint.json')
 assert len(final)==77 and len(pending)==76
 stats=[]
 for sid in map(str,range(1,8)):
  rows=[x for x in final if x['source_id']==sid];v=collections.Counter(x['verdict'] for x in rows);N=sum(sid in f.get('source_ids',[]) for f in facts.values());n=len(rows);resolved=v['PASS']+v['FAIL'];rate=v['PASS']/n if n and not v['UNVERIFIED'] else None
  stats.append({'source_id':sid,'universe':N,'sample':n,'PASS':v['PASS'],'FAIL':v['FAIL'],'UNVERIFIED':v['UNVERIFIED'],'resolved':resolved,'rate':rate,'wilson95':wilson(v['PASS'],n) if rate is not None else None,'projected_valid':N*rate if rate is not None else None,'sample_logical_bounds':[v['PASS']/n,(v['PASS']+v['UNVERIFIED'])/n] if n else None})
 outl('sample_verification_final.jsonl',final);outl('wikidata_revision_evidence.jsonl',evidence);outl('official_document_evidence.jsonl',docs);outl('verdict_change_log.jsonl',changes);outl('unverified_remaining.jsonl',pending);outl('verification_execution_log.jsonl',logs);outj('source_sample_statistics.json',stats)
 outj('run_counts.json',{'reviewed':len(final),'unverified':len(pending),'distinct_official_text_files_opened':len(seen_docs),'official_clauses_found':sum(x['inspection']=='local_official_text_clause_read' for x in docs),'official_clauses_not_found':sum(x['inspection']=='clause_not_found' for x in docs),'api_requests_in_script':0,'cache_reused':str(BASE/'recovery_20261211/wikidata_t1_responses.json'),'source_sample_counts':stats})
 print(json.dumps(json.loads((P/'run_counts.json').read_text(encoding='utf8')),ensure_ascii=False,indent=2))
if __name__=='__main__':main()
