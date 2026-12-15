import json,collections
from pathlib import Path
rows=[json.loads(x) for x in Path('data/week5/work/task3_delivery_stage_20261213/popularity_results.jsonl').read_text(encoding='utf8').splitlines()]
for prefix in ['vi_views','enwiki_views']:
 c=collections.Counter()
 for r in rows:
  val=r.get(prefix+'_2024');p=r.get(prefix+'_provenance') or {}
  if val is None:c['null']+=1;continue
  path=Path((p.get('file') or '').replace('\\','/'))
  if not path.is_file():c['no_file']+=1;continue
  try:
   data=json.loads(path.read_text(encoding='utf8')); items=(data.get('response') or data)['items']
   vals={str(x['timestamp'])[:6]:x['views'] for x in items if str(x['timestamp'])[:4]=='2024'}
   if set(vals)!={f'2024{x:02}' for x in range(1,13)}:c['incomplete']+=1
   elif sum(vals.values())!=val:c['sum_mismatch']+=1
   else:c['verified']+=1
  except Exception as e:
   c['parse_error']+=1
   if c['parse_error']<3:print(prefix,r['fact_id'],repr(e),str(path))
 print(prefix,dict(c))
