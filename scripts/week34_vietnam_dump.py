import requests,hashlib
from pathlib import Path
p=Path('data/week34_vietnam/viwiki-20261101-pages-articles.xml.bz2');url='https://dumps.wikimedia.org/viwiki/20261101/viwiki-20261101-pages-articles.xml.bz2';h={'User-Agent':'MINTQA-VI/0.1 (https://github.com/23001907-kn)'}
offset=p.stat().st_size if p.exists() else 0
if offset:h['Range']='bytes=%d-'%offset
with requests.get(url,headers=h,stream=True,timeout=(30,90)) as r:
 r.raise_for_status()
 if offset and r.status_code!=206:raise RuntimeError('Range unsupported, existing file left intact')
 with p.open('ab' if offset else 'wb') as f:
  for data in r.iter_content(1024*1024):
   if data:f.write(data);offset+=len(data)
   if offset//(100*1024*1024)!=(offset-len(data))//(100*1024*1024):print('bytes',offset,flush=True)
print('complete bytes',offset,flush=True)
