import requests,pathlib,json,datetime
P=pathlib.Path('data/week5/runs/prompt11b_20261209');s=requests.Session();s.headers['User-Agent']='MINTQA-VI-Research/1.0 (academic research)';out=[]
urls=['https://dumps.wikimedia.org/viwiki/20241201/','https://dumps.wikimedia.org/viwiki/20250101/','https://dumps.wikimedia.org/other/mediawiki_content_history/viwiki/','https://dumps.wikimedia.org/other/mediawiki_content_history/viwiki/2026-11-01/xml/bzip2/SHA256SUMS','https://archive.org/advancedsearch.php?q=identifier%3Aviwiki-20241201*&output=json']
for u in urls:
 try:
  r=s.get(u,timeout=20);out.append({'url':u,'status':r.status_code,'length':r.headers.get('Content-Length'),'content_type':r.headers.get('Content-Type'),'body_excerpt':r.text[:3000] if len(r.content)<200000 else 'response too large; not retained','time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()});print(r.status_code,u,flush=True)
 except Exception as e:out.append({'url':u,'error':str(e)});print('ERROR',u,str(e),flush=True)
try:
 p={'action':'query','prop':'revisions','titles':'Hà Nội','rvprop':'ids|timestamp','rvstart':'2024-12-31T16:59:59Z','rvdir':'older','rvlimit':1,'format':'json','formatversion':2};r=s.get('https://vi.wikipedia.org/w/api.php',params=p,timeout=20);out.append({'url':r.url,'status':r.status_code,'body_excerpt':r.text[:3000]});print('revision',r.status_code,flush=True)
except Exception as e:out.append({'url':'https://vi.wikipedia.org/w/api.php','error':str(e)})
(P/'history_probes.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
