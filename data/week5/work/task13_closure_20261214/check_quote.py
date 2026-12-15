exec(open('data/week5/work/task13_execution_20261214/dedup_probe.py',encoding='utf-8-sig').read().split('print(c);')[0])
q=collections.defaultdict(list)
for y in prev:q[norm(y.get('quote',''))].append(y)
count=collections.Counter()
for x in new:
 z=q[norm(x.get('quote',''))];count[len(z)]+=1
 if z:print(x['fact_id'],'quote matches',[(y['fact_id'],y['subject'],y['object']) for y in z])
print('counts',count)
