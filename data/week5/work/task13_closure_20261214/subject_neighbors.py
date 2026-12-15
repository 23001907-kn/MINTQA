exec(open('data/week5/work/task13_execution_20261214/dedup_probe.py',encoding='utf-8-sig').read().split("print(c);")[0])
for subject in sorted({x['subject'] for x in new}):
 sims=sorted([(difflib.SequenceMatcher(None,norm(subject),name).ratio(),name,rs[0]['fact_id']) for name,rs in g.items() if rs and difflib.SequenceMatcher(None,norm(subject),name).ratio()>=.88],reverse=True)
 print(subject,':',sims[:8])


