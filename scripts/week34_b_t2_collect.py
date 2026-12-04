import csv,json,time,requests,concurrent.futures,threading
from pathlib import Path
p=Path('data/week34_vietnam'); dest=p/'t2_b_work';dest.mkdir(exist_ok=True)
rows=list(csv.DictReader((p/'sample_1000.csv').open(encoding='utf-8-sig')))
local=threading.local()
def get(row):
 q=row['qid'];f=dest/(q+'.json')
 if f.exists(): return 'cached'
 if not hasattr(local,'s'):
  local.s=requests.Session();local.s.headers.update({'User-Agent':'MINTQA-VI-thesis-pilot/1.0 (research; contact: example@example.org)'})
 params={'action':'query','format':'json','formatversion':'2','prop':'revisions','titles':q,'rvprop':'ids|timestamp|content','rvslots':'main','rvstart':'2025-12-31T16:59:59Z','rvlimit':1}
 for i in range(4):
  try:
   r=local.s.get('https://www.wikidata.org/w/api.php',params=params,timeout=40);r.raise_for_status();j=r.json()
   if 'error' in j: raise ValueError(str(j['error']))
   f.write_text(json.dumps(j,ensure_ascii=False),encoding='utf8')
   return 'ok'
  except Exception as e:
   time.sleep(1+i*2)
 return 'error '+q
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
 for i,res in enumerate(ex.map(get,rows),1):
  if res.startswith('error') or i%50==0:print(i,res,flush=True)
