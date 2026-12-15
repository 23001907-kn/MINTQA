import datetime,json,pathlib,requests,time
p=pathlib.Path('data/week5/submission_qa_20261211');previous=json.loads(pathlib.Path('data/week5/recovery_20261211/bot_probe.json').read_text(encoding='utf8')); candidates=[x for x in previous if x.get('bot_stub')=='unknown' and x.get('pageid') and x.get('status') is None][:3]
s=requests.Session();s.headers['User-Agent']='MINTQA-VI research validation/1.0';results=[]
for x in candidates:
 params={'action':'query','format':'json','formatversion':2,'prop':'revisions','pageids':x['pageid'],'rvstart':'2024-12-31T16:59:59Z','rvlimit':1,'rvprop':'ids|timestamp|content','rvslots':'main'}
 try:
  r=s.get('https://vi.wikipedia.org/w/api.php',params=params,timeout=15);z={'qid':x['qid'],'pageid':x['pageid'],'url':r.url,'status':r.status_code,'retry_after':r.headers.get('Retry-After'),'retrieved_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'response_text':r.text};results.append(z)
  if r.status_code!=200:break
 except Exception as e:results.append({'qid':x['qid'],'error':str(e)});break
 time.sleep(1.5)
(p/'bot_targeted_responses.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print([(x['qid'],x.get('status'),x.get('error')) for x in results])