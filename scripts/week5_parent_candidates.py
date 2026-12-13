"""Prepare unverified source-one candidate facts; no inferred QIDs or pass labels."""
import csv
from pathlib import Path
p=Path('data/week5/work'); clauses=list(csv.DictReader((p/'source1_clauses.csv').open(encoding='utf-8-sig'))); facts=[]
for r in clauses:
 if not r['subject_candidate'] or r['quote'].startswith('Đổi tên'): continue
 facts.append({'fact_id':'S1-'+r['resolution']+'-'+r['clause'].zfill(3)+'-parent','source_id':'1','domain':'hành chính','label':'New_candidate','subject':r['subject_candidate']+' ('+r['province']+', mới 2025)','subject_qid':'','relation':'thuộc cấp tỉnh','object':r['province'],'object_qid':'','old_value':'','intermediate_values':'','effective_date':'2025-06-16','operation_date':'2025-07-01','passed_date':'2025-06-16','doc_url':r['url'],'quote':r['quote'],'label_source':'official_doc','check_result':'not_checked','fail_reason':'','source_clause':r['clause']})
with (p/'source1_parent_candidates.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=facts[0].keys());w.writeheader();w.writerows(facts)
print('candidate rows',len(facts),'unique IDs',len({x['fact_id'] for x in facts})); print('all QID/date/check incomplete:',sum(not x['subject_qid'] for x in facts))
