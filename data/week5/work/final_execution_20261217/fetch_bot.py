import json,time,requests,pathlib
W=pathlib.Path('data/week5');root=W/'work';out=root/'final_execution_20261217'/'bot_cache';out.mkdir(exist_ok=True)
rows=[json.loads(s) for s in (W/'delivery_current/popularity_results.jsonl').read_text(encoding='utf8').splitlines()];unknown={r['subject_qid'] for r in rows if r['bot_stub']=='unknown'}; inputs=json.loads((root/'task3_t1_bot_individual_20261213/inputs.json').read_text(encoding='utf8'));done=set();attempted=set()
for p in root.rglob('*.json'):
 try:
  if p.stat().st_size>2000000:continue
  x=json.loads(p.read_text(encoding='utf8'))
  if not isinstance(x,dict) or not isinstance(x.get('subjects'),list):continue
  for sub in x['subjects']:
   if not isinstance(sub,dict):continue
   q=sub.get('qid');
   if not q:continue
   attempted.add(q)
   if x.get('status')==200 and 'query' in x.get('response',{}):done.add(q)
 except (ValueError,KeyError,TypeError,UnicodeError,OSError):pass
s=requests.Session();s.headers['User-Agent']='MINTQA-VI academic research/1.0 (Vietnamese benchmark)';count=0
for sub in inputs:
 q=sub['qid']
 if q not in unknown or q in done or q in attempted:continue
 target=out/(q+'.json');time.sleep(4);params={'action':'query','format':'json','formatversion':2,'prop':'revisions','titles':sub['title'],'rvstart':'2024-12-31T16:59:59Z','rvlimit':1,'rvprop':'ids|timestamp|content','rvslots':'main','maxlag':5}
 try:
  resp=s.get('https://vi.wikipedia.org/w/api.php',params=params,timeout=25)
  try:body=resp.json()
  except ValueError:body={'non_json':resp.text[:300]}
  obj={'subjects':[sub],'status':resp.status_code,'url':resp.url,'response':body,'retry_after':resp.headers.get('Retry-After')}
 except Exception as e:print('network failure',q,str(e),flush=True);break
 tmp=target.with_suffix('.tmp');tmp.write_text(json.dumps(obj,ensure_ascii=False),encoding='utf8');tmp.replace(target);count+=1;print(q,resp.status_code,flush=True)
 if resp.status_code==429 or body.get('error',{}).get('code')=='maxlag':print('rate limited; stopped',flush=True);break
 if count>=20:break
print('requests',count,flush=True)

