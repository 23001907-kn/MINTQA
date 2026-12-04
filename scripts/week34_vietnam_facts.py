import csv,json
from pathlib import Path
from collections import Counter
p=Path('data/week34_vietnam');rows=list(csv.DictReader((p/'sample_1000.csv').open(encoding='utf-8-sig')));by={x['qid']:x for x in rows};entities={}
for f in (p/'popularity_raw').glob('entities_*.json'):entities.update(json.loads(f.read_text(encoding='utf-8')).get('entities',{}))
priority=['P19','P20','P131','P50','P57','P161','P58','P276','P159','P137','P840','P361','P197','P17','P495','P27']
results=[]
for x in rows:
 q=x['qid'];e=entities.get(q,{});chosen=None
 for pid in priority:
  statements=e.get('claims',{}).get(pid,[])
  statements=sorted(statements,key=lambda s:(s.get('rank')!='preferred',s.get('id','')))
  for s in statements:
   value=s.get('mainsnak',{}).get('datavalue',{})
   oid=value.get('value',{}).get('id') if value.get('type')=='wikibase-entityid' else None
   if oid in by and oid!=q and s.get('rank')!='deprecated':chosen=(pid,oid,s);break
  if chosen:break
 if chosen:
  pid,oid,s=chosen;results.append({'subject_qid':q,'subject_vi':x['title_viwiki'],'property_id':pid,'object_qid':oid,'object_vi':by[oid]['title_viwiki'],'statement_id':s.get('id'),'rank':s.get('rank'),'fact_pop':'','status':'candidate_unverified_no_corpus','source':'Wikidata current snapshot'})
with (p/'fact_pairs_candidate.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=['subject_qid','subject_vi','property_id','object_qid','object_vi','statement_id','rank','fact_pop','status','source']);w.writeheader();w.writerows(results)
print('selected',len(results),'sample subjects',len(rows),'properties',dict(Counter(x['property_id'] for x in results)))
