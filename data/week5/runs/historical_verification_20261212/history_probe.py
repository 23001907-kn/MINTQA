import pathlib,json,hashlib,urllib.parse,urllib.request,os,time
P=pathlib.Path(__file__).parent
B=P.parent/'week5_final_sync_20261212'
def sha(b): return hashlib.sha256(b).hexdigest()
def fetch(url,name):
 p=P/name
 if p.exists(): return json.loads(p.read_text(encoding='utf8'))
 try:
  req=urllib.request.Request(url,headers={'User-Agent':'MINTQA-VI research'})
  with urllib.request.urlopen(req,timeout=12) as f: b=f.read()
  obj=json.loads(b); t=p.with_suffix('.tmp'); t.write_bytes(b); os.replace(t,p); log={'url':url,'cache':name,'sha256':sha(b),'status':'ok'}
 except Exception as e: obj=None; log={'url':url,'status':'error','error':str(e)}
 with (P/'execution_log.jsonl').open('a',encoding='utf8') as f: f.write(json.dumps(log,ensure_ascii=False)+'\n')
 time.sleep(0.3); return obj
def save(name,obj,lines=False):
 p=P/name;t=p.with_suffix(p.suffix+'.tmp')
 with t.open('w',encoding='utf8',newline='\n') as f:
  if lines:
   for x in obj:f.write(json.dumps(x,ensure_ascii=False)+'\n')
  else:json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')
  f.flush();os.fsync(f.fileno())
 os.replace(t,p)
rows=[json.loads(x) for x in (B/'sample_reviews_updated.jsonl').read_text(encoding='utf8').splitlines()]
selected=[r for r in rows if r['source_id']=='2' and r['label']=='New'];assert len(selected)==29
targets={'S2-01-part-1':None,'S2-03-part-1':'Q26575','S2-05-part-1':None,'S2-09-part-2':None,'S2-14-part-2':'Q36721'}
out=[]
for r in selected:
 fid=r['fact_id']; x={'fact_id':fid,'subject':r['subject'],'relation':r['relation'],'object':r['object'],'legal_identity':r['conditions']['C4']['evidence'],'effective_date':r.get('effective_date'),'T1':'2024-12-31T16:59:59Z','qid_candidate':targets.get(fid),'property_candidate':'P1365','property_caveat':'Candidate mapping and item continuity not settled','revision_id':None,'status':'UNKNOWN','reason':'Insufficient proof of graph-wide statement absence and identity equivalence','deep_attempted':fid in targets}
 if fid in targets:
  params=urllib.parse.urlencode({'action':'wbsearchentities','search':r['subject'].split(' (')[0],'language':'vi','format':'json','limit':10})
  data=fetch('https://www.wikidata.org/w/api.php?'+params,'search_'+fid+'.json'); x['search_results']=data.get('search',[]) if data else None
  qid=targets[fid]
  if qid:
   params=urllib.parse.urlencode({'action':'query','prop':'revisions','titles':qid,'rvprop':'ids|timestamp|content','rvslots':'main','rvstart':'2024-12-31T16:59:59Z','rvdir':'older','rvlimit':1,'format':'json','formatversion':'2'})
   url='https://www.wikidata.org/w/api.php?'+params; data=fetch(url,'revision_'+fid+'.json'); x['revision_url']=url
   if data:
    pages=data.get('query',{}).get('pages',[]); rev=(pages[0].get('revisions') or [None])[0] if pages else None
    if rev:
     x['revision_id']=rev.get('revid'); x['revision_timestamp']=rev.get('timestamp'); x['response_sha256']=sha((P/('revision_'+fid+'.json')).read_bytes()); content=rev.get('slots',{}).get('main',{}).get('content')
     if content:x['historical_P1365']=json.loads(content).get('claims',{}).get('P1365',[])
 out.append(x)
save('c2_history_verification.jsonl',out,True)
save('checkpoint.json',{'input_sample_sha256':sha((B/'sample_reviews_updated.jsonl').read_bytes()),'stage':'c2_attempts_committed','c2_rows':len(out),'deep_attempts':5,'resume':'python data/week5/runs/historical_verification_20261212/history_probe.py; cached successful requests reused'})
print(json.dumps({'rows':len(out),'deep':5,'revisions':sum(bool(x['revision_id']) for x in out)}))
