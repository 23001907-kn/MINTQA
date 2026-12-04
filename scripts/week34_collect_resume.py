import json,requests,concurrent.futures,urllib.parse,time
from pathlib import Path
p=Path('data/week34');h={'User-Agent':'MINTQA-VI/0.1 (https://github.com/23001907-kn)'}
rows={}
for f in sorted(p.glob('random_*.json')):
 for x in json.loads(f.read_text(encoding='utf-8')).get('query',{}).get('random',[]):rows.setdefault(x['id'],x)
pages=list(rows.values())[:1000]
def job(x):
 pid=x['id']; mf=p/f'page_{pid}.json';vf=p/f'views_{pid}.json'
 if not mf.exists():
  try:
   r=requests.get('https://vi.wikipedia.org/w/api.php',params={'action':'query','pageids':pid,'prop':'info|pageprops|revisions','rvprop':'timestamp|user|userid','rvlimit':1,'rvdir':'newer','format':'json','formatversion':2},headers=h,timeout=25);r.raise_for_status();j=r.json()
  except Exception as e:j={'_error':str(e)}
  mf.write_text(json.dumps(j,ensure_ascii=False),encoding='utf-8')
 if not vf.exists():
  t=urllib.parse.quote(x['title'].replace(' ','_'),safe='');url='https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/vi.wikipedia/all-access/user/'+t+'/monthly/2024010100/2024123100'
  try:
   r=requests.get(url,headers=h,timeout=25);r.raise_for_status();j=r.json()
  except Exception as e:j={'_error':str(e)}
  vf.write_text(json.dumps(j,ensure_ascii=False),encoding='utf-8')
 return pid
with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
 for i,_ in enumerate(ex.map(job,pages),1):
  if i%100==0:print('completed',i,flush=True)
