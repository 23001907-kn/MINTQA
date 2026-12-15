import pathlib,hashlib,json
p=pathlib.Path('data/week5/delivery_current')
for n in ['bao_cao_tuan5.pdf','candidate_facts_20_fields.jsonl','summary.py','popularity_results.jsonl']:
 q=p/n;print(n,hashlib.sha256(q.read_bytes()).hexdigest(),sum(1 for _ in q.open(encoding='utf8')) if q.suffix=='.jsonl' else '')
