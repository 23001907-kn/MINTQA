from pathlib import Path
p=Path('data/week5/runs/week5_delivery_20261213/summary.py');s=p.read_text(encoding='utf8')
s=s.replace("facts=read(P/'candidate_facts_20_fields.jsonl');pop=read(P/'popularity_results.jsonl');historic=read(P.parent/'week5_completion_20261213'/'sample_reviews_updated.jsonl')", "facts=read(P/'candidate_facts_20_fields.jsonl');pop=read(P/'popularity_results.jsonl');historic=read(P.parent/'week5_completion_20261213'/'sample_reviews_updated.jsonl');coverage=json.loads((P.parent/'week5_completion_20261213'/'source1_resolution_coverage.json').read_text(encoding='utf8'))")
s=s.replace("return {'candidate_ids':len(facts)","return {'resolutions_complete':sum(x['coverage_status']=='COMPLETE' for x in coverage),'resolutions_total':len(coverage),'candidate_ids':len(facts)")
s=s.replace("'Nguồn 1: 0/34 nghị quyết đã kiểm kê trọn vẹn.'", "f\"Nguồn 1: {z['resolutions_complete']}/{z['resolutions_total']} nghị quyết đã kiểm kê trọn vẹn.\"")
s=s.replace('VI-TI ≥300 câu, ≥150 fact New đã kiểm chứng; hành chính ≤60%.','VI-TI ≥300 câu, ≥150 New; ≥50% câu có hop N; hành chính ≤60%.')
s=s.replace('VI-UPD ≥200 câu, ≥150 Updated; hành chính và nhân sự mỗi nhóm ≥30%.','VI-UPD ≥200 câu, ≥150 Updated; 1 hop U; hành chính, nhân sự mỗi nhóm ≥30%.')
p.write_text(s,encoding='utf8')