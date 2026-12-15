import collections,datetime,hashlib,json,pathlib,re,shutil,time,requests
R=pathlib.Path('data/week5'); O=R/'recovery_20261211'; P=R/'final_delivery'
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1048576),b''): h.update(b)
 return h.hexdigest()
def read(p):
 with open(p,encoding='utf8') as f:return [json.loads(x) for x in f if x.strip()]
def write(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def jsonl(p,rows):
 with p.open('x',encoding='utf8') as f:
  for row in rows:f.write(json.dumps(row,ensure_ascii=False,sort_keys=True)+'\n')
def main():
 rows=read(P/'candidate_facts.jsonl'); pop=read(P/'popularity_results.jsonl'); assert len(rows)==len({r['fact_id'] for r in rows}) and len(pop)==1000
 changes=[]
 for r in rows:
  if r['source_ids']==['2'] and r['relation']=='hình thành từ' and r.get('passed_date')=='2025-06-12' and r.get('effective_date') is None:
   r['effective_date']='2025-06-12';r['effective_date_basis']={'kind':'legal_effective_date','url':'https://vanban.chinhphu.vn/?classid=1&docid=213930&orggroupid=1&pageid=27160','document':'Nghị quyết 202/2025/QH15','caveat':'Nghị quyết có hiệu lực 12/06; chính quyền hoạt động 01/07. Fact còn provisional.'}
   changes.append({'fact_id':r['fact_id'],'field':'effective_date','old':None,'new':r['effective_date'],'basis':r['effective_date_basis']})
 jsonl(O/'candidate_facts.jsonl',rows);jsonl(O/'change_log.jsonl',changes)
 with (O/'popularity_results.jsonl').open('xb') as f:
  with (P/'popularity_results.jsonl').open('rb') as g:shutil.copyfileobj(g,f)
 c=collections.Counter(); rel=collections.Counter(); samples=[]; qid=re.compile(r'^Q[1-9][0-9]*$')
 for r in rows:
  s='|'.join(r['source_ids']);rel[(s,r['relation'])]+=1;c['attributions']+=len(r['source_ids']);c['has_quote']+=bool(r.get('quote'));c['has_url']+=bool(r.get('doc_url'));c['qid_both_syntax']+=bool(qid.fullmatch(str(r.get('subject_qid') or '')) and qid.fullmatch(str(r.get('object_qid') or '')));c['effective_exact_day']+=bool(re.fullmatch(r'\d{4}-\d{2}-\d{2}',str(r.get('effective_date') or '')));c['passed_exact_day']+=bool(re.fullmatch(r'\d{4}-\d{2}-\d{2}',str(r.get('passed_date') or '')));c['label_'+r['label']]+=1
  if r['in_sample']:samples.append({k:r.get(k) for k in ['fact_id','source_ids','subject_qid','object_qid','relation']})
 audit={'candidate_count':len(rows),'unique_ids':len({r['fact_id'] for r in rows}),'counts':dict(c),'relations':[{'source':a,'relation':b,'count':v} for (a,b),v in rel.items()],'samples':samples,'dates_changed':len(changes),'qid_caveat':'syntax only','dedup':'ID only; semantic duplicates unresolved','old_product_hashes':{n:sha(P/n) for n in ['candidate_facts.jsonl','popularity_results.jsonl','bao_cao_tuan5.pdf','build_delivery.py']}}
 write(O/'audit.json',audit)
 s=requests.Session();s.headers['User-Agent']='MINTQA-VI research validation/1.0'; evidence=[]
 for q in sorted({r['subject_qid'] for r in samples if r.get('subject_qid')}):
  params={'action':'query','format':'json','formatversion':2,'prop':'revisions','titles':q,'rvstart':'2024-12-31T16:59:59Z','rvlimit':1,'rvprop':'ids|timestamp|content','rvslots':'main'}
  try:
   resp=s.get('https://www.wikidata.org/w/api.php',params=params,timeout=30);evidence.append({'qid':q,'url':resp.url,'status':resp.status_code,'retry_after':resp.headers.get('Retry-After'),'retrieved_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'response':resp.json()})
   if resp.status_code==429:break
  except Exception as ex:evidence.append({'qid':q,'error':str(ex)});break
  time.sleep(1.2)
 write(O/'wikidata_t1_responses.json',evidence);print(json.dumps({'counts':c,'changed':len(changes),'api':[(x['qid'],x.get('status')) for x in evidence],'old_hashes':audit['old_product_hashes']},ensure_ascii=False))
if __name__=='__main__':main()