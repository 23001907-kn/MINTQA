import requests,hashlib,pathlib,time
p=pathlib.Path('data/week5/work/task3_historical_probe_20261213');name='viwiki-20220501-pages-articles.xml.bz2';dst=p/name;tmp=p/(name+'.part')
expected='0aa4b92bcc0dc3b6d2cea058e75184fcc7a1c6c8';size=854187270
def verify(f):
 h=hashlib.sha1()
 with f.open('rb') as z:
  for chunk in iter(lambda:z.read(8*1024*1024),b''):h.update(chunk)
 return h.hexdigest()
if dst.exists():
 if dst.stat().st_size!=size or verify(dst)!=expected:raise RuntimeError('existing file mismatch; not overwritten')
 print('already verified',flush=True);raise SystemExit
old=tmp.stat().st_size if tmp.exists() else 0
if old>size:raise RuntimeError('partial exceeds expected; preserved')
if old==size:
 if verify(tmp)!=expected:raise RuntimeError('partial checksum mismatch; preserved')
 tmp.rename(dst);print('verified preexisting partial');raise SystemExit
s=requests.Session();s.headers['User-Agent']='MINTQA-VI academic research/1.0'
r=s.get('https://archive.org/download/viwiki-20220501/'+name,headers={'Range':f'bytes={old}-'} if old else {},stream=True,timeout=(30,120));r.raise_for_status()
if old and r.status_code!=206:raise RuntimeError('range ignored; partial preserved')
start=time.monotonic();mark=old;n=old
with tmp.open('ab' if old else 'xb') as f:
 for chunk in r.iter_content(2*1024*1024):
  if chunk:f.write(chunk);n+=len(chunk)
  if n-mark>=100*1024*1024:print('bytes',n,'seconds',round(time.monotonic()-start),flush=True);mark=n
r.close()
digest=verify(tmp);print('bytes',n,'sha1',digest,flush=True)
if n!=size or digest!=expected:raise RuntimeError('checksum mismatch; partial preserved')
tmp.rename(dst);print('verified',dst,flush=True)
