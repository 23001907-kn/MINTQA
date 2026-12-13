"""Expand source-2 merger events into binary, explicitly unverified candidates."""
import csv
from pathlib import Path
p=Path('data/week5/work')
with (p/'source2_mergers.csv').open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
facts=[]
for r in rows:
 for i,old in enumerate(r['old_units'].split(' | '),1):
  facts.append({'fact_id':f"S2-{int(r['clause']):02d}-part-{i}",'source_id':'2','domain':'hành chính','label':'New_candidate','subject':r['new']+' (mới 2025)','subject_qid':'','relation':'hình thành từ','object':old+' (trước sắp xếp 2025)','object_qid':'','effective_date':r['effective_date'],'operation_date':r['operation_date'],'passed_date':r['passed_date'],'doc_url':r['url'],'quote':r['quote'],'label_source':'official_doc','check_result':'not_checked'})
with (p/'source2_origin_candidates.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=facts[0].keys());w.writeheader();w.writerows(facts)
print('candidate facts',len(facts),'unique IDs',len({x['fact_id'] for x in facts}),'events',len(rows))
