import requests,json,pathlib
queries=['viwiki 20241201 pages articles','viwiki 20250101 wikipedia dump','identifier:viwiki*202412*','identifier:viwiki*202501*']
s=requests.Session(); s.headers['User-Agent']='MINTQA-VI/1.0 research';out=[]
for q in queries:
 try:
  r=s.get('https://archive.org/advancedsearch.php',params={'q':q,'fl[]':'identifier','rows':20,'output':'json'},timeout=20);z={'query':q,'status':r.status_code};z['response']=r.json().get('response') if r.ok else None
 except Exception as ex:z={'query':q,'error':str(ex)}
 out.append(z)
pathlib.Path('data/week5/final_delivery/archive_queries.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps(out,ensure_ascii=False,indent=2))