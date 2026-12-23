import collections,json
from pathlib import Path
p=Path('data/week5');w=p/'work/final_closure_20261220';rd=lambda f:[json.loads(s) for s in f.read_text(encoding='utf8').splitlines() if s.strip()];facts=rd(p/'delivery_current/candidate_facts_20_fields.jsonl');audit=[x for x in rd(p/'work/sprint06_20261218/automated_clause_reconciliation.jsonl') if x['resolution']=='1668'];rows=[x for x in facts if x['source_id']=='1' and x['fact_id'].startswith(('S1-1668-','1668-1-'))];by=collections.defaultdict(list)
for row in rows:by[row['subject']].append(row)
parent='thu\u1ed9c c\u1ea5p t\u1ec9nh';origin='h\u00ecnh th\u00e0nh t\u1eeb';regular=[x for x in audit if x['status']=='NAME_COUNT_MATCH'];assert len(audit)==95 and len(regular)==89
for z in regular:
 m=by[z['subject']];assert len([x for x in m if x['relation']==parent])==1;assert {x['fact_id'] for x in m if x['relation']==origin}==set(z['origin_ids'])
for n,expected in [(65,2),(66,2),(67,2),(93,3),(94,4),(95,4)]:
 m=by[next(x['subject'] for x in rows if x['fact_id']==f'S1-1668-{n:03}-parent')];assert len([x for x in m if x['relation']==origin])==expected
assert len(rows)==361 and sum(x['label']=='Updated' for x in rows)==8
c={'new_units':95,'parent_relations':95,'predecessor_mentions':258,'unchanged_units':8,'updated_parent_relations':8,'raw_extracted_triples':361};d={'resolution':'1668/NQ-UBTVQH15','extraction_status':'EXTRACTION_COMPLETE','entity_resolution_status':'PARTIAL','benchmark_verification_status':'NOT_SOURCE_WIDE_VERIFIED','coverage':c,'evidence':{'regular':'89 regular clauses checked by subject and source IDs.','specials':'Six parser exceptions checked against signed source, including numeric names.','unchanged':'nq1668_added_evidence.json; eight prior districts supported by official proposals with 2024 inventory.'},'limitations':['Extraction is not global identity dedup, QID or C1-C5 verification.','Individual exact fact effective dates remain unverified.']};(w/'nq1668_extraction_decision.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(c)
