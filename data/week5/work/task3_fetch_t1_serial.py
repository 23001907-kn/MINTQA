"""Polite serial historical revision fetch; stops at first rate limit."""
import json,time,requests
from pathlib import Path
D=Path('data/week5/work/task3_t1_bot_individual_20261213'); subjects=json.loads((D/'inputs.json').read_text(encoding='utf8'))
s=requests.Session();s.headers.update({'User-Agent':'MINTQA-VI academic research/1.0 (Vietnamese benchmark)'})
for i,sub in enumerate(subjects):
 prior=D/('batch_%03d.json'%i); out=D/('serial_%03d.json'%i)
 def good(p):
  try:
   x=json.loads(p.read_text(encoding='utf8'));return x.get('status')==200 and 'query' in x.get('response',{})
  except Exception:return False
 if good(prior) or good(out):continue
 time.sleep(7)
 params={'action':'query','format':'json','formatversion':2,'prop':'revisions','titles':sub['title'],'rvstart':'2024-12-31T16:59:59Z','rvlimit':1,'rvprop':'ids|timestamp|content','rvslots':'main','maxlag':5}
 try:
  resp=s.get('https://vi.wikipedia.org/w/api.php',params=params,timeout=35)
  try:body=resp.json()
  except ValueError:body={'non_json':resp.text[:300]}
  obj={'subjects':[sub],'status':resp.status_code,'url':resp.url,'response':body,'retry_after':resp.headers.get('Retry-After')}
 except Exception as e:
  print('network failure',i,str(e),flush=True);break
 temp=out.with_suffix('.tmp');temp.write_text(json.dumps(obj,ensure_ascii=False),encoding='utf8');temp.replace(out)
 print(i,resp.status_code,sub['qid'],flush=True)
 if resp.status_code==429 or (isinstance(body,dict) and body.get('error',{}).get('code')=='maxlag'):
  print('rate limit: stopped; retry-after',resp.headers.get('Retry-After'),flush=True);break
