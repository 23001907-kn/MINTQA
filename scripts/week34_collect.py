import json,time,datetime,requests,concurrent.futures,urllib.parse,csv,random
from pathlib import Path
from collections import Counter
out=Path('data/week34'); out.mkdir(parents=True,exist_ok=True)
h={'User-Agent':'MINTQA-VI/0.1 (https://github.com/23001907-kn)'}
def get(url,params=None):
 for attempt in range(3):
  try:
   r=requests.get(url,params=params,headers=h,timeout=35);r.raise_for_status();return r.json()
  except Exception as e:
   if attempt==2:return {'_error':str(e)}
   time.sleep(2**attempt)
api='https://vi.wikipedia.org/w/api.php'
rows={}
for i in range(3):
 data=get(api,{'action':'query','list':'random','rnnamespace':0,'rnlimit':500,'format':'json','formatversion':2})
 (out/f'random_{i}.json').write_text(json.dumps(data,ensure_ascii=False),encoding='utf-8')
 for p in data.get('query',{}).get('random',[]):rows[p['id']]={'pageid':p['id'],'title':p['title']}
 if len(rows)>=1000:break
pages=list(rows.values())[:1000]
for start in range(0,len(pages),50):
 batch=pages[start:start+50]
 data=get(api,{'action':'query','pageids':'|'.join(str(x['pageid']) for x in batch),'prop':'info|pageprops|revisions','rvprop':'timestamp|user|userid','rvlimit':1,'rvdir':'newer','inprop':'','format':'json','formatversion':2})
 (out/f'metadata_{start//50:02}.json').write_text(json.dumps(data,ensure_ascii=False),encoding='utf-8')
 for p in data.get('query',{}).get('pages',[]):
  row=rows[p['pageid']]; rev=(p.get('revisions') or [{}])[0]
  row.update(qid=p.get('pageprops',{}).get('wikibase_item'),length_current=p.get('length'),created=rev.get('timestamp'),creator=rev.get('user'),creator_id=rev.get('userid'))
 print('metadata',start+len(batch),flush=True)
users=sorted(set(x.get('creator') for x in pages if x.get('creator')))
bots={}
for start in range(0,len(users),50):
 data=get(api,{'action':'query','list':'users','ususers':'|'.join(users[start:start+50]),'usprop':'groups','format':'json','formatversion':2})
 (out/f'users_{start//50:02}.json').write_text(json.dumps(data,ensure_ascii=False),encoding='utf-8')
 for u in data.get('query',{}).get('users',[]):bots[u['name']]='bot' in u.get('groups',[])
for x in pages:x['creator_current_bot_group']=bots.get(x.get('creator'))
def views(x):
 title=urllib.parse.quote(x['title'].replace(' ','_'),safe='')
 url='https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/vi.wikipedia/all-access/user/'+title+'/monthly/2024010100/2024123100'
 j=get(url); vals=j.get('items',[])
 return x['pageid'], {'months':len(vals),'sum_2024':sum(a['views'] for a in vals) if len(vals)==12 else None,'error':j.get('_error')}
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
 for i,(pid,v) in enumerate(ex.map(views,pages),1):
  rows[pid]['vi_views_2024']=v['sum_2024'];rows[pid]['views_months']=v['months'];rows[pid]['views_error']=v['error']
  if i%100==0:print('views',i,flush=True)
(out/'entities.json').write_text(json.dumps(pages,ensure_ascii=False,indent=2),encoding='utf-8')
with (out/'entities.csv').open('w',encoding='utf-8-sig',newline='') as f:
 cols=sorted(set().union(*(x.keys() for x in pages))); w=csv.DictWriter(f,fieldnames=cols);w.writeheader();w.writerows(pages)
print('done',len(pages),flush=True)
