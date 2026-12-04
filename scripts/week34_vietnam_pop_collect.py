import csv,json,requests,concurrent.futures,urllib.parse,time
from pathlib import Path
p=Path('data/week34_vietnam');raw=p/'popularity_raw';rows=list(csv.DictReader((p/'sample_1000.csv').open(encoding='utf-8-sig')));entities={}
for f in sorted(raw.glob('entities_*.json')):entities.update(json.loads(f.read_text(encoding='utf-8')).get('entities',{}))
h={'User-Agent':'MINTQA-VI/0.1 (https://github.com/23001907-kn)'}
def request(url,params=None):
 for n in range(3):
  try:
   r=requests.get(url,params=params,headers=h,timeout=25)
   if r.status_code in (404,410):return {'_http_status':r.status_code}
   r.raise_for_status();return r.json()
  except Exception as e:
   if n==2:return {'_error':str(e)}
   time.sleep(1+n)
def job(x):
 q=x['qid']; ent=entities.get(q,{});links=ent.get('sitelinks',{}); et=links.get('enwiki',{}).get('title')
 for lang,title in [('vi',x['title_viwiki']),('en',et)]:
  f=raw/f'{lang}views_{q}.json'
  if f.exists():continue
  if not title:j={'_missing_sitelink':True}
  else:
   title=urllib.parse.quote(title.replace(' ','_'),safe='');url=f'https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/{lang}.wikipedia/all-access/user/{title}/monthly/2024010100/2024123100';j=request(url)
  f.write_text(json.dumps(j,ensure_ascii=False),encoding='utf-8')
 f=raw/f'inlinks_{q}.json'
 if not f.exists():
  pages=[];cont={};seen=set();error=None
  for n in range(50):
   params={'action':'query','list':'backlinks','bltitle':x['title_viwiki'],'blnamespace':0,'blfilterredir':'nonredirects','bllimit':'max','format':'json','formatversion':2};params.update(cont)
   j=request('https://vi.wikipedia.org/w/api.php',params)
   if '_error' in j or '_http_status' in j or 'error' in j:error=j;break
   pages.append(j)
   for b in j.get('query',{}).get('backlinks',[]):seen.add(b['pageid'])
   cont=j.get('continue',{})
   if not cont:break
  result={'count':len(seen),'complete':not cont and error is None,'error':error,'responses':pages}
  f.write_text(json.dumps(result,ensure_ascii=False),encoding='utf-8')
 return q
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
 for i,_ in enumerate(ex.map(job,rows),1):
  if i%50==0:print('popularity',i,flush=True)
