import collections,json
from pathlib import Path
p=Path('data/week5');w=p/'work/final_closure_20261220';rd=lambda f:[json.loads(s) for s in f.read_text(encoding='utf8').splitlines() if s.strip()];facts=rd(p/'delivery_current/candidate_facts_20_fields.jsonl');audit=[x for x in rd(p/'work/sprint06_20261218/automated_clause_reconciliation.jsonl') if x['resolution']=='1678'];rows=[x for x in facts if x['source_id']=='1' and x['fact_id'].startswith(('S1-1678-','1678-1-'))];by=collections.defaultdict(list)
for row in rows:by[row['subject']].append(row)
parent='thu\u1ed9c c\u1ea5p t\u1ec9nh';origin='h\u00ecnh th\u00e0nh t\u1eeb';regular=[x for x in audit if x['status']=='NAME_COUNT_MATCH'];assert len(audit)==121 and len(regular)==121
for z in regular:
 m=by[z['subject']];assert len([x for x in m if x['relation']==parent])==1;assert {x['fact_id'] for x in m if x['relation']==origin}==set(z['origin_ids'])
assert len(rows)==533 and sum(x['label']=='Updated' for x in rows)==9
c={'new_units':121,'parent_relations':121,'predecessor_mentions':403,'unchanged_units':9,'updated_parent_relations':9,'raw_extracted_triples':533};d={'resolution':'1678/NQ-UBTVQH15','extraction_status':'EXTRACTION_COMPLETE','entity_resolution_status':'PARTIAL','benchmark_verification_status':'NOT_SOURCE_WIDE_VERIFIED','coverage':c,'evidence':{'clauses':'All 121 regular clauses checked by subject and source IDs.','unchanged':'nq1678_added_evidence.json; nine unchanged units and pre-reorganization districts corroborated.'},'limitations':['Extraction is not global identity dedup, QID or C1-C5 verification.','Exact fact effective dates remain unverified.']};(w/'nq1678_extraction_decision.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(c)
