import requests,time,pathlib,hashlib,json,datetime
P=pathlib.Path('data/week5/runs/week5_completion_20261212')
items=[('qd_1608_2024.pdf','https://datafiles.chinhphu.vn/cpp/files/vbpq/2024/12/1608-ttg.signed.pdf'),('qd_2129_2025.pdf','https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/9/2129-ttg.signed.pdf'),('qd_202_2025.pdf','https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/6/202qh.signed.pdf'),('quangninh_secretary_2024.html','https://xaydungchinhsach.chinhphu.vn/bo-chinh-tri-chi-dinh-dieu-dong-tan-bi-thu-tinh-uy-11924102612583555.htm'),('quangninh_secretary_2025.html','https://xaydungchinhsach.chinhphu.vn/dong-chi-quan-minh-cuong-giu-chuc-vu-bi-thu-tinh-uy-quang-ninh-11925120310041018.htm')]
s=requests.Session();s.headers['User-Agent']='MINTQA-VI/1.0 (academic research; careful verification)'
log=[]
for name,url in items:
 p=P/name
 if p.exists():
  log.append({'url':url,'file':str(p),'status':'cached','sha256':hashlib.sha256(p.read_bytes()).hexdigest()});continue
 try:
  r=s.get(url,timeout=20)
  entry={'url':url,'http_status':r.status_code,'retrieved_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'retry_after':r.headers.get('Retry-After')}
  if r.status_code==200 and len(r.content)>100:
   p.write_bytes(r.content);entry.update(file=str(p),sha256=hashlib.sha256(r.content).hexdigest(),bytes=len(r.content))
  log.append(entry)
  if r.status_code==429:break
 except requests.RequestException as e:log.append({'url':url,'error':str(e)})
 time.sleep(1)
(P/'request_log.json').write_text(json.dumps(log,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print([(x['url'],x.get('http_status'),x.get('error')) for x in log])
