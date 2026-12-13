"""Provisional counts only; identity-based deduplication is still pending."""
import csv,json
from pathlib import Path
p=Path('data/week5/work'); result=[]
for name,source,relation in [('source1_parent_candidates.csv','1','thuộc cấp tỉnh'),('source1_origin_candidates.csv','1','hình thành từ'),('source2_origin_candidates.csv','2','hình thành từ')]:
 with (p/name).open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
 result.append({'source_id':source,'relation':relation,'raw_candidate_rows':len(rows),'dedup_identity_count':None,'both_qids':sum(bool(x.get('subject_qid') and x.get('object_qid')) for x in rows),'day_precision_recorded':sum(bool(x.get('effective_date')) and len(x['effective_date'])==10 for x in rows),'verified_pass':sum(x.get('check_result')=='pass' for x in rows),'note':'partial source; label unverified; date is resolution effective date, not necessarily fact effective date; no cross-source deduplication'})
(p/'counts_provisional.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(result,ensure_ascii=False,indent=2))
