"""Select a reproducible preliminary sample from source-2 merger candidates.
This is not the required per-source sample: the source-2 population is incomplete.
"""
import csv,random
from pathlib import Path
p=Path('data/week5/work')
with (p/'source2_origin_candidates.csv').open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
rows.sort(key=lambda x:x['fact_id']); chosen=random.Random(20261208).sample(rows,min(30,len(rows)))
for r in chosen:
 r.update(sample_seed='20261208',population_scope='52 merger-origin candidates only; source 2 incomplete',triple_check='pending',new_t1_check='pending',identity_check='pending',unique_answer_check='pending',review='pending')
with (p/'source2_preliminary_sample.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=chosen[0].keys());w.writeheader();w.writerows(chosen)
print('preliminary sample',len(chosen),'population',len(rows),'reviewed',sum(r['review']!='pending' for r in chosen))
