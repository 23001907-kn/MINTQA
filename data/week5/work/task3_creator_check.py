import requests,json,time
from pathlib import Path
url='https://vi.wikipedia.org/w/api.php'; h={'User-Agent':'MINTQA-VI academic research/1.0 (Vietnamese benchmark)'}
qs=[{'action':'query','format':'json','formatversion':2,'prop':'revisions','pageids':'1463304','rvlimit':1,'rvdir':'newer','rvprop':'ids|timestamp|user|userid'},{'action':'query','format':'json','formatversion':2,'list':'logevents','letype':'rights','letitle':'User:Cheers!-bot','leprop':'ids|timestamp|details|title','lelimit':'max'}]
out=[]
for q in qs:
 time.sleep(7)
 try:
  r=requests.get(url,params=q,headers=h,timeout=30);out.append({'url':r.url,'status':r.status_code,'response':r.json()});print(r.status_code,flush=True)
  if r.status_code==429:break
 except Exception as e:print(str(e));break
p=Path('data/week5/work/task3_t1_bot_individual_20261213/bot_creator_api_check.json');p.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
