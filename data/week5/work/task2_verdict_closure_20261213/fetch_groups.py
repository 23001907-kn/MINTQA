import json, pathlib, time, requests, hashlib, datetime
p=pathlib.Path('data/week5/work/task2_verdict_closure_20261213'); cache=p/'wikidata_api';cache.mkdir(exist_ok=True)
rows=[json.loads(x) for x in pathlib.Path('data/week5/work/task2_c4_20261213/sample_reviews_updated.jsonl').read_text(encoding='utf8').splitlines()]
groups={}
for r in rows:
 if r['source_id']=='2' and r['label']=='New': groups.setdefault(r['subject'],[]).append(r)
s=requests.Session();s.headers['User-Agent']='MINTQA-VI Research Data Verification/1.0 (Wikimedia research)'
log=[]
def get(params,filename):
 f=cache/filename
 if f.exists(): return json.loads(f.read_text(encoding='utf8'))
 try:
  response=s.get('https://www.wikidata.org/w/api.php',params=params,timeout=25)
  info={'request_url':response.url,'status_code':response.status_code}
  if response.status_code!=200: log.append(info);return None
  data=response.json();f.write_text(json.dumps(data,ensure_ascii=False),encoding='utf8');info['sha256']=hashlib.sha256(f.read_bytes()).hexdigest();log.append(info);time.sleep(2)
  return data
 except Exception as e:log.append({'error':str(e),'file':filename});return None
for i,(subject,facts) in enumerate(groups.items()):
 name=subject.split(' (')[0]; search=get({'action':'wbsearchentities','search':name,'language':'vi','format':'json','limit':5},f'search_{i:02d}.json')
 hits=(search or {}).get('search',[])
 # candidate label search does not prove post-merger legal identity
 q=hits[0]['id'] if hits else None
 hist=get({'action':'query','prop':'revisions','titles':q,'rvprop':'ids|timestamp|content','rvslots':'main','rvstart':'2024-12-31T16:59:59Z','rvdir':'older','rvlimit':1,'format':'json','formatversion':'2'},f'revision_{q}.json') if q else None
 pages=(hist or {}).get('query',{}).get('pages',[]); rev=((pages[0].get('revisions') or [None])[0] if pages else None)
 result={'subject':subject,'fact_ids':[x['fact_id'] for x in facts],'query':name,'search_results':hits,'qid_candidate':q,'qid_identity_verified':False,'revision_id':rev.get('revid') if rev else None,'timestamp':rev.get('timestamp') if rev else None,'status':'UNKNOWN','reason':'Cần kiểm tra ánh xạ quan hệ và danh tính pháp lý mới/cũ; QID tìm kiếm không chứng minh đồng nhất.'}
 if rev:
  data=json.loads(rev['slots']['main']['content']); result['property_P1365']=data.get('claims',{}).get('P1365',[]);result['revision_url']='https://www.wikidata.org/w/index.php?oldid='+str(rev['revid'])
 with (p/'revision_groups.jsonl').open('a',encoding='utf8') as f: f.write(json.dumps(result,ensure_ascii=False)+'\n')
 print(i,subject,q,result['revision_id'],flush=True)
 (p/'api_log.json').write_text(json.dumps(log,ensure_ascii=False,indent=2),encoding='utf8')
