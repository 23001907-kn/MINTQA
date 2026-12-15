import json,time,requests,pathlib,collections
root=pathlib.Path('data/week5/work'); old=root/'task3_t1_bot_individual_20261213'; out=root/'task3_bot_batch_20261213'; out.mkdir(exist_ok=True)
rows=[json.loads(s) for s in open('data/week5/delivery_current/popularity_results.jsonl',encoding='utf8')]
unknown={r['subject_qid'] for r in rows if r['bot_stub']=='unknown'}
inputs=json.loads((old/'inputs.json').read_text(encoding='utf8'))
done=set()
for p in list(old.glob('batch_*.json'))+list(old.glob('serial_*.json')):
 try:
  x=json.loads(p.read_text(encoding='utf8'))
  if x.get('status')==200 and 'query' in x.get('response',{}):done.add(x['subjects'][0]['qid'])
 except Exception:pass
s=requests.Session();s.headers.update({'User-Agent':'MINTQA-VI academic research/1.0 (Vietnamese benchmark)'})
count=0
for sub in inputs:
 if sub['qid'] not in unknown or sub['qid'] in done:continue
 target=out/(sub['qid']+'.json')
 if target.exists():continue
 time.sleep(4)
 params={'action':'query','format':'json','formatversion':2,'prop':'revisions','titles':sub['title'],'rvstart':'2024-12-31T16:59:59Z','rvlimit':1,'rvprop':'ids|timestamp|content','rvslots':'main','maxlag':5}
 try:
  resp=s.get('https://vi.wikipedia.org/w/api.php',params=params,timeout=25)
  try:body=resp.json()
  except ValueError:body={'non_json':resp.text[:300]}
  obj={'subjects':[sub],'status':resp.status_code,'url':resp.url,'response':body,'retry_after':resp.headers.get('Retry-After')}
 except Exception as e: print('network failure',sub['qid'],str(e),flush=True);break
 tmp=target.with_suffix('.tmp');tmp.write_text(json.dumps(obj,ensure_ascii=False),encoding='utf8');tmp.replace(target)
 print(sub['qid'],resp.status_code,flush=True);count+=1
 if resp.status_code==429 or body.get('error',{}).get('code')=='maxlag':print('rate limit: stopped',flush=True);break
print('requests',count,flush=True)
