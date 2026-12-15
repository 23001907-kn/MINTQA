import requests,json,pathlib,datetime,shutil,psutil
urls={'viwiki_202412':'https://dumps.wikimedia.org/viwiki/20241201/','viwiki_202501':'https://dumps.wikimedia.org/viwiki/20250101/','history_directory':'https://dumps.wikimedia.org/other/mediawiki_content_history/viwiki/2026-11-01/xml/bzip2/','archive_search':'https://archive.org/advancedsearch.php?q=identifier%3A%28viwiki-20250101%2A%29&fl%5B%5D=identifier&output=json','pageviews_probe':'https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/vi.wikipedia/all-access/user/H%C3%A0_N%E1%BB%99i/monthly/20240101/20241231'}
s=requests.Session();s.headers['User-Agent']='MINTQA-VI/1.0 (research; Vietnamese QA benchmark)'; result={'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'disk_free_bytes':shutil.disk_usage('.').free,'available_ram_bytes':psutil.virtual_memory().available,'probes':{}}
for k,u in urls.items():
 try:
  r=s.get(u,timeout=18);z={'url':u,'status':r.status_code,'response_bytes':len(r.content)}
  if k=='history_directory' and r.ok:
   import re
   files=re.findall(r'href="([^"]+\.xml\.bz2)"[^\n]*?\s(\d{7,})\s*$',r.text,re.M); z['files_parsed']=len(files);z['size_bytes']=sum(int(v) for _,v in files);z['html_sha256']=__import__('hashlib').sha256(r.content).hexdigest()
  if k=='archive_search' and r.ok:z['json']=r.json()
  if k=='pageviews_probe' and r.ok:z['months']=len(r.json().get('items',[]))
  result['probes'][k]=z
 except Exception as ex:result['probes'][k]={'url':u,'error':str(ex)}
p=pathlib.Path('data/week5/final_delivery/network_probes.json');p.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps(result,ensure_ascii=False,indent=2))