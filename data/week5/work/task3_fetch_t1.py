"""Recover T1 article revisions for subject titles cross-checked against Wikidata T1."""
import json,time,requests,hashlib,concurrent.futures
from pathlib import Path
P=Path('data/week5'); OUT=P/'work/task3_t1_bot_individual_20261213'; OUT.mkdir(parents=True,exist_ok=True)
rows=[json.loads(x) for x in (P/'delivery_current/popularity_results.jsonl').read_text(encoding='utf8').splitlines()]
sub={r['subject_qid']:r for r in rows}
eligible=[]
for q,r in sorted(sub.items()):
 if r.get('bot_stub')!='unknown':continue
 try:
  d=json.loads(Path('data/week34_vietnam/t1_audit/wd_'+q+'.json').read_text(encoding='utf8'))
  rev=d['query']['pages'][0]['revisions'][0]
  if rev['timestamp']>'2024-12-31T16:59:59Z':continue
  e=json.loads(rev['slots']['main']['content'])
  title=e['sitelinks']['viwiki']['title']
  if title!=r['subject_viwiki'] or '|' in title:continue
  eligible.append({'qid':q,'title':title,'wd_t1_revision':rev['revid']})
 except (OSError,KeyError,IndexError,TypeError,ValueError):pass
chunks=[eligible[i:i+1] for i in range(0,len(eligible),1)]
(OUT/'inputs.json').write_text(json.dumps(eligible,ensure_ascii=False,indent=2),encoding='utf8')
def fetch(item):
 i,chunk=item; dest=OUT/('batch_%03d.json'%i)
 if dest.exists():
  try:
   old=json.loads(dest.read_text(encoding='utf8'))
   if old.get('status')==200 and old.get('subjects')==chunk:return i,'cached'
  except Exception:pass
 url='https://vi.wikipedia.org/w/api.php'
 params={'action':'query','format':'json','formatversion':2,'prop':'revisions','titles':'|'.join(x['title'] for x in chunk),'rvstart':'2024-12-31T16:59:59Z','rvlimit':1,'rvprop':'ids|timestamp|content','rvslots':'main','maxlag':5}
 status=None; body=None; error=None
 for attempt in range(3):
  try:
   resp=requests.get(url,params=params,headers={'User-Agent':'MINTQA-VI academic research/1.0 (Vietnamese benchmark)'},timeout=45)
   status=resp.status_code; body=resp.json()
   if status==200 and 'error' not in body:break
   error=str(body.get('error',{}))[:500]
  except Exception as e:error=str(e)[:500]
  time.sleep(2**attempt)
 record={'subjects':chunk,'status':status,'error':error,'url':resp.url if status else url,'response':body}
 tmp=dest.with_suffix('.tmp');tmp.write_text(json.dumps(record,ensure_ascii=False),encoding='utf8');tmp.replace(dest)
 return i,str(status)+(' '+str(error) if error else '')
print('eligible',len(eligible),'chunks',len(chunks),flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
 for i,status in pool.map(fetch,enumerate(chunks)): print('batch',i,status,flush=True)
