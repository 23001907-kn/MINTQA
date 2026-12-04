import csv,json,requests,concurrent.futures,time,hashlib
from pathlib import Path
p=Path('data/week34_vietnam/bot_survey');r=list(csv.DictReader((p/'bot_sample.csv').open(encoding='utf-8-sig')));users=sorted({x['creator'] for x in r if x['creator'] and x['creator_id'] not in ('','0')});h={'User-Agent':'MINTQA-VI/0.1 (https://github.com/23001907-kn)'}
def task(user):
 key=hashlib.sha256(user.encode('utf8')).hexdigest(); f=p/('rights_'+key+'.json')
 if f.exists():return
 params={'action':'query','list':'logevents','letype':'rights','letitle':'User:'+user,'leprop':'timestamp|details|title','lelimit':'max','format':'json','formatversion':2};pages=[];error=None
 for i in range(10):
  try:
   r=requests.get('https://vi.wikipedia.org/w/api.php',params=params,headers=h,timeout=30);r.raise_for_status();j=r.json()
   if 'error' in j:raise ValueError(str(j['error']))
  except Exception as e:error=str(e);break
  pages.append(j);cont=j.get('continue')
  if not cont:break
  params.update(cont)
 result={'username':user,'responses':pages,'complete':bool(pages and not pages[-1].get('continue') and error is None),'error':error}
 f.write_text(json.dumps(result,ensure_ascii=False),encoding='utf8')
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
 for i,_ in enumerate(ex.map(task,users),1):
  if i%25==0:print('histories',i,'of',len(users),flush=True)
