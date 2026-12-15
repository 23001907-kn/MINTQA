import json,collections,hashlib
from pathlib import Path
P=Path('data/week5/work/task1_delivery_1656_20261213/candidate_facts_20_fields.jsonl')
O=Path('data/week5/work/task1_semantic_scan_20261213')
rows=[json.loads(x) for x in P.read_text(encoding='utf8').splitlines()]
assert len({x['fact_id'] for x in rows})==len(rows)
out=[]
for sid in map(str,range(1,8)):
 part=[x for x in rows if sid in str(x['source_id']).split('|')]
 ids=sorted(x['fact_id'] for x in part)
 m={'source_id':sid,'status':'PARTIAL','universe_closed':False,'scope':'existing candidate IDs only; not full verified semantic universe','candidate_count':len(ids),'labels':dict(collections.Counter(x['label'] for x in part)),'fact_ids':ids,'fact_ids_sha256':hashlib.sha256(('\n'.join(ids)+'\n').encode()).hexdigest(),'raw_fact_count':None,'semantic_unique_count':None,'verified_both_qid_count':None,'verified_exact_date_count':None,'distinct_events':None,'limitations':'Candidate identity, semantic deduplication, temporal dates, completeness and QID verification remain incomplete.'}
 (O/('source_'+sid+'_inventory.json')).write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
 out.append({k:v for k,v in m.items() if k!='fact_ids'})
print(json.dumps(out,ensure_ascii=False,indent=2))
