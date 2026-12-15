import requests,hashlib,time
from pathlib import Path
base='https://dumps.wikimedia.org/viwiki/20260301/'
name='viwiki-20260301-pages-articles.xml.bz2'
out=Path('data/week5/work/task3_dump_20260301');out.mkdir(parents=True,exist_ok=True)
headers={'User-Agent':'MINTQA-VI academic research/1.0'}
s=requests.Session();s.headers.update(headers)
r=s.get(base+'viwiki-20260301-sha1sums.txt',timeout=45);r.raise_for_status()
line=next(x for x in r.text.splitlines() if x.endswith(' '+name)); expected=line.split()[0]
(out/'sha1sums.txt').write_text(r.text,encoding='utf8')
tmp=out/(name+'.part'); old=tmp.stat().st_size if tmp.exists() else 0
headers={'Range':'bytes=%d-'%old} if old else {}
r=s.get(base+name,headers=headers,stream=True,timeout=(30,120));r.raise_for_status()
if old and r.status_code!=206:raise RuntimeError('Server ignored range; partial file preserved')
print('download status',r.status_code,'existing',old,'remaining',r.headers.get('Content-Length'),flush=True)
h=hashlib.sha1()
if old:
 with tmp.open('rb') as f:
  for chunk in iter(lambda:f.read(8*1024*1024),b''):h.update(chunk)
start=time.monotonic();n=old;mark=n
with tmp.open('ab' if old else 'wb') as f:
 for chunk in r.iter_content(chunk_size=2*1024*1024):
  if not chunk:continue
  f.write(chunk);h.update(chunk);n+=len(chunk)
  if n-mark>=100*1024*1024:
   print('bytes',n,'elapsed',round(time.monotonic()-start),flush=True);mark=n
actual=h.hexdigest()
print('downloaded',n,'sha1',actual,'expected',expected,flush=True)
if actual!=expected:raise RuntimeError('SHA1 mismatch, partial file retained')
tmp.replace(out/name)
