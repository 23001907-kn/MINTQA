import csv,json,random,requests,concurrent.futures,time
from pathlib import Path
p=Path('data/week34_vietnam');out=p/'bot_survey';out.mkdir(exist_ok=True);rows=list(csv.DictReader((p/'sample_1000.csv').open(encoding='utf-8-sig'))); rng=random.Random(42);sample=[]
for group in ['people','places','organizations','works','events']:
 items=sorted([x for x in rows if x['group']==group],key=lambda x:x['qid']);sample.extend(rng.sample(items,min(40,len(items))))
(out/'sample.json').write_text(json.dumps(sample,ensure_ascii=False,indent=2),encoding='utf8')
h={'User-Agent':'MINTQA-VI/0.1 (https://github.com/23001907-kn)'}
def req(params):
 for i in range(3):
  try:
   r=requests.get('https://vi.wikipedia.org/w/api.php',params=params,headers=h,timeout=25);r.raise_for_status();return r.json()
  except Exception as e:
   if i==2:return {'_error':str(e)}
   time.sleep(i+1)
def job(x):
 path=out/('page_'+x['qid']+'.json')
 if path.exists():return
 j=req({'action':'query','titles':x['title_viwiki'],'prop':'info|revisions','rvprop':'timestamp|user|userid','rvlimit':1,'rvdir':'newer','format':'json','formatversion':2})
 path.write_text(json.dumps(j,ensure_ascii=False),encoding='utf8')
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
 for i,_ in enumerate(ex.map(job,sample),1):
  if i%25==0:print('pages',i,flush=True)
users=set()
for x in sample:
 j=json.loads((out/('page_'+x['qid']+'.json')).read_text(encoding='utf8'))
 for page in j.get('query',{}).get('pages',[]):
  for rev in page.get('revisions',[]):
   if rev.get('user') and rev.get('userid',0)>0:users.add(rev['user'])
users=sorted(users)
for i in range(0,len(users),50):
 j=req({'action':'query','list':'users','ususers':'|'.join(users[i:i+50]),'usprop':'groups','format':'json','formatversion':2})
 (out/('users_%03d.json'%i)).write_text(json.dumps(j,ensure_ascii=False),encoding='utf8');print('users',i+50,flush=True)
