exec(open('data/week5/work/task13_execution_20261214/dedup_probe.py',encoding='utf-8-sig').read().split('print(c);')[0])
for x in [r for r in prev if '1656' in r['fact_id']][:12]:print(x['fact_id'],repr(x['subject']),repr(x['object']),repr((x['quote'] or '')[:90]))
print('1656',sum('1656' in x['fact_id'] for x in prev));print('noquote',sum(not x['quote'] for x in prev)); print('no url',sum(not x['doc_url'] for x in prev))
