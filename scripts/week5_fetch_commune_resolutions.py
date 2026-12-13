import json, re
from pathlib import Path
import requests
from bs4 import BeautifulSoup
INDEX='https://xaydungchinhsach.chinhphu.vn/toan-van-34-nghi-quyet-cua-ubtvqh-ve-sap-xep-cac-don-vi-hanh-chinh-cap-xa-119250616215143373.htm'
out=Path('data/week5/source1'); out.mkdir(parents=True,exist_ok=True)
s=requests.Session(); s.headers['User-Agent']='MINTQA research source collection'
r=s.get(INDEX,timeout=60); r.raise_for_status()
urls={}
for a in BeautifulSoup(r.content,'html.parser').find_all('a',href=True):
 u=a['href']; m=re.search(r'toan-van-nghi-quyet-so-(16\d\d)-nq-ubtvqh15',u)
 if m: urls[m.group(1)]=u
urls.update({'1657':'https://nvsk.vnanet.vn/print/toan-van-nghi-quyet-so-1657-nq-ubtvqh15-sap-xep-cac-don-vi-hanh-chinh-cap-xa-cua-tinh-cao-bang-nam-2025-172061.vna','1679':'https://xaydungchinhsach.chinhphu.vn/toan-van-nghi-quyet-1679-nq-ubtvqh15-sap-xep-cac-don-vi-hanh-chinh-cap-xa-cua-tinh-quang-ninh-nam-2025-119250616230259772.htm'})
manifest=[]
for n in map(str,range(1654,1688)):
 item={'resolution':n,'url':urls.get(n),'status':'missing_link'}
 if n in urls:
  try:
   r=s.get(urls[n],timeout=60); r.raise_for_status(); page=BeautifulSoup(r.content,'html.parser')
   for t in page(['script','style','nav','footer']): t.decompose()
   text=page.get_text('\n',strip=True); (out/f'{n}.txt').write_text(text,encoding='utf-8')
   item.update(status='downloaded',characters=len(text))
  except requests.RequestException as e: item.update(status='error',error=str(e))
 manifest.append(item); print(n,item['status'],flush=True)
(out/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')

