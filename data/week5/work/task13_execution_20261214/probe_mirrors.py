import requests,time
for host in ['ia601507.us.archive.org','ia801507.us.archive.org']:
 u='https://'+host+'/6/items/viwiki-20220501/viwiki-20220501-pages-articles.xml.bz2';t=time.monotonic()
 try:
  r=requests.get(u,headers={'Range':'bytes=12582912-13107199','User-Agent':'MINTQA-VI academic research/1.0'},timeout=(10,30));print(host,r.status_code,r.headers.get('Content-Range'),len(r.content),round(time.monotonic()-t,2),flush=True)
 except Exception as e: print(host,type(e).__name__,str(e)[:100],flush=True)
