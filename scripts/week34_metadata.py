import json,requests,time,concurrent.futures
from pathlib import Path
p=Path('data/week34');api='https://vi.wikipedia.org/w/api.php'; headers={'User-Agent':'MINTQA-VI/0.1 (https://github.com/23001907-kn)'}
ids=[]
for f in sorted(p.glob('random_*.json')):
 for a in json.loads(f.read_text(encoding='utf-8')).get('query',{}).get('random',[]):
  if a['id'] not in ids:ids.append(a['id'])
ids=ids[:1000]
def one(pid):
 try:
  r=requests.get(api,params={'action':'query','pageids':pid,'prop':'info|pageprops|revisions','rvprop':'timestamp|user|userid','rvlimit':1,'rvdir':'newer','format':'json','formatversion':2},headers=headers,timeout=25);r.raise_for_status();return pid,r.json()
 except Exception as e:return pid,{'_error':str(e)}
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
 for i,(pid,j) in enumerate(ex.map(one,ids),1):
  (p/f'page_{pid}.json').write_text(json.dumps(j,ensure_ascii=False),encoding='utf-8')
  if i%100==0:print('page',i,flush=True)
