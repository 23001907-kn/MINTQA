import csv,json,requests,time
from pathlib import Path
p=Path('data/week34_vietnam');raw=p/'popularity_raw';rows=list(csv.DictReader((p/'sample_1000.csv').open(encoding='utf-8-sig')))
h={'User-Agent':'MINTQA-VI/0.1 (https://github.com/23001907-kn)'}
for x in rows:
 f=raw/f"inlinks_{x['qid']}.json";j=json.loads(f.read_text(encoding='utf-8'))
 if j.get('complete') or not j.get('responses') or j.get('error'):continue
 pages=j['responses'];seen={b['pageid'] for pg in pages for b in pg.get('query',{}).get('backlinks',[])};cont=pages[-1].get('continue',{})
 for i in range(1000):
  params={'action':'query','list':'backlinks','bltitle':x['title_viwiki'],'blnamespace':0,'blfilterredir':'nonredirects','bllimit':'max','format':'json','formatversion':2};params.update(cont)
  try:
   r=requests.get('https://vi.wikipedia.org/w/api.php',params=params,headers=h,timeout=30);r.raise_for_status();pg=r.json()
   if 'error' in pg:raise RuntimeError(str(pg['error']))
  except Exception as e:j['error']=str(e);break
  pages.append(pg);seen.update(b['pageid'] for b in pg.get('query',{}).get('backlinks',[]));cont=pg.get('continue',{})
  if (i+1)%20==0:
   j.update(count=len(seen),complete=False,responses=pages);f.write_text(json.dumps(j,ensure_ascii=False),encoding='utf-8');print(x['qid'],len(seen),flush=True)
  if not cont:break
 j.update(count=len(seen),complete=not cont and not j.get('error'),responses=pages);f.write_text(json.dumps(j,ensure_ascii=False),encoding='utf-8');print('finished',x['qid'],len(seen),j['complete'],flush=True)
