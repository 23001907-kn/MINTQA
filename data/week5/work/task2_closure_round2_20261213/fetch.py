import requests,time,json,pathlib,hashlib,email.utils,datetime
p=pathlib.Path('data/week5/work/task2_closure_round2_20261213'); p.mkdir(parents=True,exist_ok=True);cache=p/'wikidata_api'; cache.mkdir(exist_ok=True)
s=requests.Session();s.headers['User-Agent']='MINTQA-VI academic research/1.0'
src=pathlib.Path('data/week5/work/task2_verdict_closure_20261213/revision_groups.jsonl')
gs=[json.loads(x) for x in src.read_text(encoding='utf8').splitlines() if not json.loads(x).get('revision_id')]
log=[];results=[]
def fetch(params,name):
 f=cache/name
 if f.exists(): return json.loads(f.read_text(encoding='utf8'))
 for attempt in range(2):
  try:
   r=s.get('https://www.wikidata.org/w/api.php',params=params,timeout=20)
  except requests.RequestException as e:
   log.append({'error':str(e),'attempt':attempt+1});return None
  rec={'url':r.url,'status':r.status_code,'retry_after':r.headers.get('Retry-After'),'attempt':attempt+1};log.append(rec)
  if r.status_code==200:
   data=r.json();f.write_text(json.dumps(data,ensure_ascii=False),encoding='utf8');rec['sha256']=hashlib.sha256(f.read_bytes()).hexdigest();time.sleep(4);return data
  if r.status_code!=429:return None
  value=r.headers.get('Retry-After');delay=10*(2**attempt)
  if value:
   try: delay=max(delay,int(value))
   except ValueError:
    try: delay=max(delay,int((email.utils.parsedate_to_datetime(value)-datetime.datetime.now(datetime.timezone.utc)).total_seconds())+1)
    except (ValueError,TypeError): return None
  if delay>45: return None
  time.sleep(delay)
 return None
for i,g in enumerate(gs):
 q=g['query'];d=fetch({'action':'wbsearchentities','search':q,'language':'vi','format':'json','limit':5},f'search_{i}.json')
 if d is None:break
 hits=d.get('search',[]);qid=hits[0]['id'] if hits else None
 if not qid: continue
 h=fetch({'action':'query','prop':'revisions','titles':qid,'rvprop':'ids|timestamp|content','rvslots':'main','rvstart':'2024-12-31T16:59:59Z','rvdir':'older','rvlimit':1,'format':'json','formatversion':'2'},f'revision_{qid}.json')
 if h is None:break
 pages=h.get('query',{}).get('pages',[]); rev=(pages[0].get('revisions') or [None])[0] if pages else None
 if not rev:continue
 ent=json.loads(rev['slots']['main']['content']);results.append({'subject':g['subject'],'fact_ids':g['fact_ids'],'qid_candidate':qid,'qid_identity_verified':False,'revision_id':rev['revid'],'timestamp':rev['timestamp'],'url':'https://www.wikidata.org/w/index.php?oldid='+str(rev['revid']),'P1365':ent.get('claims',{}).get('P1365',[]),'conclusion':'UNKNOWN: mapping/danh tính QID chưa được chứng minh'})
 print(g['subject'],qid,rev['revid'],flush=True)
(p/'api_log.json').write_text(json.dumps(log,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
(p/'revision_groups.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in results),encoding='utf8')
print('groups',len(results),'http',[(x.get('status'),x.get('retry_after')) for x in log],flush=True)
