import requests,json,pathlib,time
p=pathlib.Path('data/week5/work/task3_historical_probe_20261213');p.mkdir(exist_ok=True)
s=requests.Session();s.headers['User-Agent']='MINTQA-VI academic research/1.0'
queries=[('wikimedia_202501','https://dumps.wikimedia.org/viwiki/20250101/viwiki-20250101-pages-articles.xml.bz2',None),('wikimedia_202412','https://dumps.wikimedia.org/viwiki/20241201/viwiki-20241201-pages-articles.xml.bz2',None),('ia_january','https://archive.org/advancedsearch.php',{'q':'viwiki-20250101','output':'json','rows':20}),('ia_december','https://archive.org/advancedsearch.php',{'q':'viwiki-20241201','output':'json','rows':20})]
out=[]
for key,url,params in queries:
 try:
  r=s.get(url,params=params,headers={'Range':'bytes=0-0'},timeout=25,stream=True);x={'name':key,'url':r.url,'status':r.status_code,'headers':{k:r.headers.get(k) for k in ('Content-Type','Content-Length','Content-Range','Retry-After')}}
  if 'advancedsearch' in url and r.status_code==200:x['body']=r.json()
  r.close()
 except Exception as e:x={'name':key,'error':str(e)}
 out.append(x);print(key,x.get('status'),x.get('error',''),flush=True)
(p/'probe.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
