from pathlib import Path
p=Path('data/week5/delivery_current/summary.py');s=p.read_text(encoding='utf8')
a=" source5_matrix=read(WEEK5/'work'/'final_execution_20261217'/'source5_matrix_reconciled.jsonl')";b=a+"\n hanoi_ev=json.loads((WEEK5/'work'/'final_execution_20261217'/'hanoi_chair_decision_evidence.json').read_text(encoding='utf8'))";assert a in s;s=s.replace(a,b)
a="'source5_endpoint_review':dict(collections.Counter(r['status'] for r in source5_matrix))";b="'source5_verified_date_in_reviewed_scope':sum(r['fact_id']==hanoi_ev['fact_id'] and r['effective_date']==hanoi_ev['decision_date'] for r in facts),'source5_endpoint_review':dict(collections.Counter(r['status'] for r in source5_matrix))";assert a in s;s=s.replace(a,b)
a="Nguồn 5: 1/68 vị trí đã đối chiếu hai mốc và ngày.";b="Nguồn 5: 1/68 vị trí đủ hai mốc; 1 ngày có quyết định.";assert a in s;s=s.replace(a,b);p.write_text(s,encoding='utf8')
