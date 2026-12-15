import datetime,hashlib,json,pathlib,requests,time
P=pathlib.Path('data/week5/final_three_tasks_20261211');urls=['https://vpf.vn/tin-tuc/tin-vleague/vong-25-lpbank-v-league-1-2024-25-thep-xanh-nam-dinh-bao-ve-thanh-cong-chuc-vo-dich/','https://vpf.vn/match/quang-nam-vs-thep-xanh-nam-dinh-2/']
s=requests.Session();s.headers['User-Agent']='MINTQA-VI-research/1.0';out=[]
for i,u in enumerate(urls):
 try:
  r=s.get(u,timeout=20);rec={'url':u,'status':r.status_code,'fetched_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sha256':hashlib.sha256(r.content).hexdigest()}
  if r.status_code==200:(P/f'vpf_evidence_{i}.html').write_bytes(r.content);rec['file']=f'vpf_evidence_{i}.html'
  out.append(rec)
  if r.status_code==429:break
 except Exception as e:out.append({'url':u,'error':str(e)});break
 time.sleep(1)
(P/'vpf_evidence_manifest.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print([(x.get('status'),x.get('file')) for x in out])