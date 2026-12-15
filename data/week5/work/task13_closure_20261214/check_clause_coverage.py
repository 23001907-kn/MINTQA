exec(open('data/week5/work/task13_execution_20261214/dedup_probe.py',encoding='utf-8-sig').read().split('print(c);')[0])
for y in prev:
 if '1656' in y['fact_id'] or '1656-nq-ubtvqh15' in (y['doc_url'] or ''):
  m=re.search(r'(?:S1-)?1656-(?:1-)?(\d{3})',y['fact_id'])
  if not m or 17<=int(m.group(1))<=51:print('EXCEPTION',y['fact_id'],y['subject'])

