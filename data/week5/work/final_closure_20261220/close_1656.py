import collections,json
from pathlib import Path
p=Path('data/week5');w=p/'work/final_closure_20261220';rd=lambda f:[json.loads(s) for s in f.read_text(encoding='utf8').splitlines() if s.strip()];facts=rd(p/'delivery_current/candidate_facts_20_fields.jsonl');audit=[x for x in rd(p/'work/sprint06_20261218/automated_clause_reconciliation.jsonl') if x['resolution']=='1656'];rows=[x for x in facts if x['source_id']=='1' and x['fact_id'].startswith(('S1-1656-','1656-1-'))];by=collections.defaultdict(list)
for row in rows:by[row['subject']].append(row)
parent='thu\u1ed9c c\u1ea5p t\u1ec9nh';origin='h\u00ecnh th\u00e0nh t\u1eeb';regular=[x for x in audit if x['status']=='NAME_COUNT_MATCH'];assert len(audit)==126 and len(regular)==94
for z in regular:
 m=by[z['subject']];assert len([x for x in m if x['relation']==parent])==1;assert {x['fact_id'] for x in m if x['relation']==origin}==set(z['origin_ids'])
for n,expected in [(11,11),(99,3)]:
 m=by[next(x['subject'] for x in rows if x['fact_id']==f'S1-1656-{n:03}-parent')];assert len([x for x in m if x['relation']==origin])==expected
batch=json.loads((w/'nq1656_batch_added.json').read_text(encoding='utf8'));assert len(batch['clauses'])==30 and len(batch['added_fact_ids'])==199
for n in batch['clauses']:
 m=by[next(x['subject'] for x in rows if x['fact_id']==f'S1-1656-{n:03}-parent')];assert len([x for x in m if x['relation']==origin])==sum(x.startswith(f'S1-1656-{n:03}-origin-closure-') for x in batch['added_fact_ids'])
assert len(rows)==921 and sum(x['label']=='Updated' for x in rows)==0
c={'new_units':126,'parent_relations':126,'predecessor_mentions':795,'unchanged_units':0,'updated_parent_relations':0,'raw_extracted_triples':921};d={'resolution':'1656/NQ-UBTVQH15','extraction_status':'EXTRACTION_COMPLETE','entity_resolution_status':'PARTIAL','benchmark_verification_status':'NOT_SOURCE_WIDE_VERIFIED','coverage':c,'evidence':{'regular':'94 regular clauses checked by subject and source IDs.','specials':'Thirty missing special clauses manually enumerated against signed text; 199 candidates added with original whole/partial/remainder wording preserved.','clause_11':'Eleven predecessor rows use legacy IDs and match signed text.','clause_99':'Three predecessors present; one accent placement variant.','unchanged':'Official summary reports 126 new wards and communes; no unchanged unit in this resolution.'},'limitations':['Extraction is not global identity dedup, QID or C1-C5 verification.','Scope and legal identities for individual facts remain to be independently verified.']};(w/'nq1656_extraction_decision.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(c)
