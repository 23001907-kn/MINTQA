exec(open('data/week5/work/task13_execution_20261214/dedup_probe.py',encoding='utf-8-sig').read().split('print(c);')[0])
h=collections.defaultdict(list)
for y in prev:
 if '1656' in y['fact_id'] or '1656-nq-ubtvqh15' in (y['doc_url'] or ''):h[norm(y['subject'])].append(y)
for subject in sorted({x['subject'] for x in new}):
 sims=sorted([(round(difflib.SequenceMatcher(None,norm(subject),name).ratio(),2),name,rs[0]['fact_id']) for name,rs in h.items() if difflib.SequenceMatcher(None,norm(subject),name).ratio()>=.72],reverse=True)
 print(subject,':',sims[:7])
