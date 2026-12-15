import datetime,json,pathlib,requests,shutil
P=pathlib.Path('data/week5/final_three_tasks_20261211');urls=[
 'https://dumps.wikimedia.your.org/viwiki/20241201/',
 'https://dumps.wikimedia.your.org/viwiki/20250101/',
 'https://ftp.acc.umu.se/mirror/wikimedia.org/dumps/viwiki/20241201/',
 'https://ftp.acc.umu.se/mirror/wikimedia.org/dumps/viwiki/20250101/']
s=requests.Session();s.headers['User-Agent']='MINTQA-VI-research/1.0';out=[]
for u in urls:
 try:
  r=s.get(u,timeout=12,stream=True);out.append({'url':u,'resolved_url':r.url,'status':r.status_code,'content_length':r.headers.get('Content-Length'),'content_type':r.headers.get('Content-Type'),'retrieved_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'snapshot_date_expected':u.rstrip('/').split('/')[-1],'checksum':None,'note':'directory metadata probe only; no snapshot downloaded'});r.close()
 except Exception as e:out.append({'url':u,'error':str(e)})
(P/'mirror_probes.json').write_text(json.dumps({'disk_free_bytes':shutil.disk_usage('.').free,'probes':out},ensure_ascii=False,indent=2)+'\n',encoding='utf8');print([(x['url'],x.get('status'),x.get('error')) for x in out])