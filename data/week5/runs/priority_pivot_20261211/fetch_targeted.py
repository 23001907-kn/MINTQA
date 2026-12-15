import datetime,hashlib,json,pathlib,time,requests
P=pathlib.Path('data/week5/runs/priority_pivot_20261211');obs=json.loads((P/'targeted_evidence.json').read_text(encoding='utf8'));s=requests.Session();s.headers['User-Agent']='MINTQA-VI-research/1.0';results=[]
for index in [0,1,3,5]:
 x=obs[index]
 try:
  r=s.get(x['url'],timeout=20);result={'observation_index':index,'requested_url':x['url'],'response_url':r.url,'status':r.status_code,'retrieved_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'retry_after':r.headers.get('Retry-After'),'sha256':hashlib.sha256(r.content).hexdigest()}
  if r.status_code==200:
   name='official_evidence_'+str(index)+'.html';(P/name).write_bytes(r.content);result['saved_file']=name
  results.append(result)
  if r.status_code==429:break
 except Exception as ex:results.append({'observation_index':index,'error':str(ex)});break
 time.sleep(1.2)
(P/'evidence_fetch_log.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print([(x['observation_index'],x.get('status'),x.get('error')) for x in results])