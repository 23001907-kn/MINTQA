import hashlib, pathlib, re, requests, time
p=pathlib.Path('data/week5/work/task3_historical_probe_20261213')
name='viwiki-20220501-pages-articles.xml.bz2'; dst=p/name; part=p/(name+'.part'); size=854187270; expected='0aa4b92bcc0dc3b6d2cea058e75184fcc7a1c6c8'
if dst.exists(): raise SystemExit('Complete destination exists; preserving')
start=part.stat().st_size if part.exists() else 0
if not 0<=start<size: raise SystemExit('Unexpected partial size; preserving')
s=requests.Session();s.headers['User-Agent']='MINTQA-VI academic research/1.0'
r=s.get('https://archive.org/download/viwiki-20220501/'+name,headers={'Range':f'bytes={start}-'},stream=True,timeout=(30,90));r.raise_for_status()
cr=r.headers.get('Content-Range','');m=re.fullmatch(r'bytes (\d+)-(\d+)/(\d+)',cr)
if r.status_code!=206 or not m or (int(m[1]),int(m[2]),int(m[3]))!=(start,size-1,size):
 r.close();raise SystemExit(f'Unsafe response {r.status_code} Content-Range={cr!r}; file preserved')
print('resume',start,'Content-Range',cr,flush=True);n=start;mark=start;t=time.monotonic()
with part.open('ab') as f:
 for chunk in r.iter_content(262144):
  if chunk:f.write(chunk);n+=len(chunk)
  if n-mark>=4*1024*1024:
   f.flush();print('bytes',n,'elapsed',round(time.monotonic()-t,1),flush=True);mark=n
r.close()
if n!=size:raise SystemExit(f'incomplete {n}/{size}; file preserved')
h=hashlib.sha1()
with part.open('rb') as f:
 for b in iter(lambda:f.read(8388608),b''):h.update(b)
if h.hexdigest()!=expected:raise SystemExit('SHA1 mismatch; file preserved')
part.rename(dst);print('DOWNLOAD_COMPLETE sha1',h.hexdigest(),flush=True)
