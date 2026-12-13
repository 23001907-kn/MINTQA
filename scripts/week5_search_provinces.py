"""Cache Wikidata search suggestions for province names. Results are never accepted QIDs."""
import csv,json,time
from pathlib import Path
import requests
p=Path('data/week5'); work=p/'work'; cache=p/'qid_search'; cache.mkdir(parents=True,exist_ok=True)
with (work/'source2_origin_candidates.csv').open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
names=set()
for r in rows:
 for k in ('subject','object'):
  names.add(r[k].replace(' (mới 2025)','').replace(' (trước sắp xếp 2025)',''))
s=requests.Session(); s.headers['User-Agent']='MINTQA-VI/0.1 (research; Wikidata identity review)'
results=[]
for i,name in enumerate(sorted(names),1):
 key=f'{i:03d}.json'; file=cache/key
 entry=json.loads(file.read_text(encoding='utf8')) if file.exists() else None
 if entry and entry.get('query') != name: raise RuntimeError('Cached name order changed; stop to avoid mismatches')
 if not entry or entry.get('status') != 'ok':
  entry={'query':name,'status':'error','suggestions':[]}
  try:
   r=s.get('https://www.wikidata.org/w/api.php',params={'action':'wbsearchentities','search':name,'language':'vi','format':'json','limit':10},timeout=40); r.raise_for_status(); j=r.json()
   if 'error' in j: raise ValueError(str(j['error']))
   entry.update(status='ok',suggestions=[{'qid':x['id'],'label':x.get('label',''),'description':x.get('description','')} for x in j.get('search',[])])
  except (requests.RequestException,ValueError) as e: entry['error']=str(e)
  file.write_text(json.dumps(entry,ensure_ascii=False,indent=2),encoding='utf8'); time.sleep(2)
 results.append(entry); print(i,'/',len(names),entry['status'],flush=True)
 if entry['status'] != 'ok': break
(work/'source2_qid_suggestions.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')

