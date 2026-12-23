import collections,json
from pathlib import Path
p=Path('data/week5');w=p/'work/final_closure_20261220';rd=lambda f:[json.loads(s) for s in f.read_text(encoding='utf8').splitlines() if s.strip()];facts=rd(p/'delivery_current/candidate_facts_20_fields.jsonl');audit=[x for x in rd(p/'work/sprint06_20261218/automated_clause_reconciliation.jsonl') if x['resolution']=='1686'];rows=[x for x in facts if x['source_id']=='1' and x['fact_id'].startswith(('S1-1686-','1686-1-'))];by=collections.defaultdict(list)
for row in rows:by[row['subject']].append(row)
parent='thu\u1ed9c c\u1ea5p t\u1ec9nh';origin='h\u00ecnh th\u00e0nh t\u1eeb';regular=[x for x in audit if x['status']=='NAME_COUNT_MATCH'];assert len(audit)==145 and len(regular)==143
for z in regular:
 m=by[z['subject']];assert len([x for x in m if x['relation']==parent])==1;assert {x['fact_id'] for x in m if x['relation']==origin}==set(z['origin_ids'])
for n,expected in [(1,2),(46,4)]:
 m=by[next(x['subject'] for x in rows if x['fact_id']==f'S1-1686-{n:03}-parent')];assert len([x for x in m if x['relation']==origin])==expected
assert len(rows)==703 and sum(x['label']=='Updated' for x in rows)==21
c={'new_units':145,'parent_relations':145,'predecessor_mentions':537,'unchanged_units':21,'updated_parent_relations':21,'raw_extracted_triples':703};d={'resolution':'1686/NQ-UBTVQH15','extraction_status':'EXTRACTION_COMPLETE','entity_resolution_status':'PARTIAL','benchmark_verification_status':'NOT_SOURCE_WIDE_VERIFIED','coverage':c,'evidence':{'regular':'143 regular clauses checked by subject and source IDs.','specials':'Two exceptions checked; four missing clause 46 predecessor candidates added.','unchanged':'nq1686_added_evidence.json; 21 unchanged units and prior districts supported by official proposal.'},'limitations':['Extraction is not global identity dedup, QID or C1-C5 verification.','Individual T1 continuity and fact effective dates remain unverified.']};(w/'nq1686_extraction_decision.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(c)
