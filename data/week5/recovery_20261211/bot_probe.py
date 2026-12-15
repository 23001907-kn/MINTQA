import json,pathlib,time,datetime,requests,sys
sys.path.insert(0,str(pathlib.Path.cwd()))
from src.week5_popularity_11c import clean
O=pathlib.Path('data/week5/recovery_20261211'); old=pathlib.Path('data/week5/final_delivery/popularity_results.jsonl')
rows=[json.loads(x) for x in old.open(encoding='utf8')];subjects={}
for x in rows: subjects.setdefault(x['subject_qid'],x)
s=requests.Session();s.headers['User-Agent']='MINTQA-VI research validation/1.0'; out=[];seen=set()
for q,x in subjects.items():
 p=pathlib.Path('data/week34_vietnam/t1_audit')/('vi_'+q+'.json')
 if not p.exists():continue
 try: page=json.loads(p.read_text(encoding='utf8'))['query']['pages'][0]; pid=page['pageid']
 except (KeyError,IndexError):continue
 if pid in seen:continue
 seen.add(pid);rec={'qid':q,'pageid':pid,'title':page.get('title'),'subject_type':x['subject_type'],'bot_stub':'unknown'}
 params={'action':'query','format':'json','formatversion':2,'prop':'revisions','pageids':pid,'rvstart':'2024-12-31T16:59:59Z','rvlimit':1,'rvprop':'ids|timestamp|content','rvslots':'main'}
 try:
  z=s.get('https://vi.wikipedia.org/w/api.php',params=params,timeout=20);rec.update({'url':z.url,'status':z.status_code,'retry_after':z.headers.get('Retry-After'),'response':z.json(),'retrieved_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})
  if z.status_code==429:out.append(rec);break
  rev=rec['response']['query']['pages'][0].get('revisions',[])
  if rev:
   text=rev[0]['slots']['main']['content'];plaintext,_=clean(text);rec['conservative_cleaned_length']=len(plaintext);rec['revision_id']=rev[0]['revid'];rec['revision_timestamp']=rev[0]['timestamp']
   if len(plaintext)>=3000:rec['bot_stub']='false';rec['reason']='Conservative prose length >= 3000 at T1; excludes stub condition; review of cleaning method still recommended.'
 except Exception as e:rec['error']=str(e)
 out.append(rec)
 if len(out)>=15:break
 time.sleep(1.2)
(O/'bot_probe.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
print([(r['qid'],r.get('status'),r.get('conservative_cleaned_length'),r['bot_stub']) for r in out])