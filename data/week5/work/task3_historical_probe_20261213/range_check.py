import requests
u='https://archive.org/download/viwiki-20220501/viwiki-20220501-pages-articles.xml.bz2'
r=requests.get(u,headers={'User-Agent':'MINTQA-VI academic research/1.0','Range':'bytes=0-1023'},stream=True,timeout=30)
print('status',r.status_code,'url',r.url,'length',r.headers.get('Content-Length'),'range',r.headers.get('Content-Range'),'type',r.headers.get('Content-Type'));print('first_bytes',next(r.iter_content(16),b'').hex());r.close()
