import csv,requests,json,concurrent.futures,time
from pathlib import Path
p=Path('data/week34_vietnam');raw=p/'t1_audit';raw.mkdir(exist_ok=True); rows=list(csv.DictReader((p/'sample_1000.csv').open(encoding='utf-8-sig')));h={'User-Agent':'MINTQA-VI/0.1 (https://github.com/23001907-kn)'}
def req(url,params):
 for i in range(3):
  try:
   r=requests.get(url,params=params,headers=h,timeout=30);r.raise_for_status();j=r.json()
   if 'error' in j: raise ValueError(str(j['error']))
   return j
  except Exception as e:
   if i==2:return {'_error':str(e)}
   time.sleep(i+1)
def job(x):
 for k,url,title in [('vi','https://vi.wikipedia.org/w/api.php',x['title_viwiki']),('wd','https://www.wikidata.org/w/api.php',x['qid'])]:
  f=raw/(k+'_'+x['qid']+'.json')
  if f.exists():continue
  params={'action':'query','prop':'revisions','titles':title,'rvstart':'2024-12-31T16:59:59Z','rvdir':'older','rvlimit':1,'rvprop':'ids|timestamp'+('|content' if k=='wd' else ''),'format':'json','formatversion':2}
  if k=='wd':params['rvslots']='main'
  j=req(url,params);f.write_text(json.dumps(j,ensure_ascii=False),encoding='utf-8')
 return x['qid']
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
 for i,_ in enumerate(ex.map(job,rows),1):
  if i%50==0:print('audited',i,flush=True)
