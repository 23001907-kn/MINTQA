import datetime,json,pathlib,requests,sys,time
sys.path.insert(0,str(pathlib.Path.cwd()))
from src.week5_popularity_11c import clean
P=pathlib.Path('data/week5/final_three_tasks_20261211');rows=[json.loads(x) for x in (P/'popularity_results.jsonl').open(encoding='utf8')]
previous=json.loads(pathlib.Path('data/week5/recovery_20261211/bot_probe.json').read_text(encoding='utf8'))+json.loads(pathlib.Path('data/week5/submission_qa_20261211/bot_targeted_responses.json').read_text(encoding='utf8'))
skip={x['qid'] for x in previous};subjects={}
for x in rows:
 if x['bot_stub']=='unknown' and x['subject_qid'] not in skip:subjects.setdefault(x['subject_qid'],x)
s=requests.Session();s.headers['User-Agent']='MINTQA-VI-research/1.0';out=[];seen=set()
for q,x in subjects.items():
 cache=pathlib.Path('data/week34_vietnam/t1_audit')/('vi_'+q+'.json')
 try:pg=json.loads(cache.read_text(encoding='utf8'))['query']['pages'][0];pid=pg['pageid']
 except (FileNotFoundError,KeyError,IndexError):continue
 if pid in seen:continue
 seen.add(pid);record={'qid':q,'pageid':pid,'subject_type':x['subject_type'],'bot_stub':'unknown'}
 params={'action':'query','format':'json','formatversion':2,'prop':'revisions','pageids':pid,'rvstart':'2024-12-31T16:59:59Z','rvlimit':1,'rvprop':'ids|timestamp|content','rvslots':'main'}
 try:
  r=s.get('https://vi.wikipedia.org/w/api.php',params=params,timeout=18);record.update({'url':r.url,'status':r.status_code,'retry_after':r.headers.get('Retry-After'),'retrieved_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'response_text':r.text})
  if r.status_code!=200:out.append(record);break
  z=r.json()['query']['pages'][0].get('revisions',[])
  if z:
   rev=z[0];text,_=clean(rev['slots']['main']['content']);record.update({'revision_id':rev['revid'],'revision_timestamp':rev['timestamp'],'conservative_cleaned_length':len(text)})
   if len(text)>=3000:record.update({'bot_stub':'false','reason':'T1 conservative cleaned prose >=3000 chars; short-text condition false; cleaning method requires review'})
 except Exception as e:record['error']=str(e);out.append(record);break
 out.append(record)
 if len(out)>=10:break
 time.sleep(1.2)
(P/'bot_targeted_responses.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print([(x['qid'],x.get('status'),x.get('conservative_cleaned_length'),x['bot_stub']) for x in out])