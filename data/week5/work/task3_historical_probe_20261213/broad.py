import requests,json,pathlib
p=pathlib.Path('data/week5/work/task3_historical_probe_20261213');s=requests.Session();s.headers['User-Agent']='MINTQA-VI academic research/1.0';qs=['identifier:viwiki* AND year:2025','title:(viwiki) AND year:2025','identifier:viwiki* AND year:2024']
out=[]
for q in qs:
 try:
  r=s.get('https://archive.org/advancedsearch.php',params={'q':q,'output':'json','rows':50,'fl[]':['identifier','title','date']},timeout=30);x={'q':q,'status':r.status_code,'body':r.json() if r.status_code==200 else None}
 except Exception as e:x={'q':q,'error':str(e)}
 out.append(x);print(q,x.get('status'),x.get('body',{}).get('response',{}).get('numFound'),flush=True)
(p/'broad_search.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
