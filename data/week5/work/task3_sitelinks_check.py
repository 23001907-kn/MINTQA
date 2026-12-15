import json,collections
from pathlib import Path
p=Path('data/week5/work/task3_delivery_stage_20261213/popularity_results.jsonl')
rows=[json.loads(x) for x in p.read_text(encoding='utf8').splitlines()]
c=collections.Counter()
for r in rows:
 if r.get('sitelinks_T1') is None:c['null']+=1;continue
 p=r.get('sitelinks_T1_provenance') or {}
 try:
  f=Path(p['file'].replace('\\','/')); data=json.loads(f.read_text(encoding='utf8'))
  rev=data['query']['pages'][0]['revisions'][0]; ent=json.loads(rev['slots']['main']['content'])
  if rev['timestamp']>'2024-12-31T16:59:59Z':c['too_late']+=1
  elif rev['revid']!=p['revision_id']:c['revision_mismatch']+=1
  elif len(ent['sitelinks'])!=r['sitelinks_T1']:c['sum_mismatch']+=1
  else:c['verified']+=1
 except Exception as e:
  c['error']+=1
  if c['error']<3:print(type(e).__name__,str(e),p)
print('sitelinks:',dict(c))
