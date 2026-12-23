import collections,json
from pathlib import Path
p=Path('data/week5'); w=p/'work/final_closure_20261220';read=lambda f:[json.loads(s) for s in f.read_text(encoding='utf8').splitlines() if s.strip()]
facts=read(p/'delivery_current/candidate_facts_20_fields.jsonl'); audit=[x for x in read(p/'work/sprint06_20261218/automated_clause_reconciliation.jsonl') if x['resolution']=='1667']; rows=[x for x in facts if x['source_id']=='1' and (x['fact_id'].startswith('S1-1667-') or x['fact_id'].startswith('1667-1-'))]; by=collections.defaultdict(list)
for row in rows:by[row['subject']].append(row)
parent='thu\u1ed9c c\u1ea5p t\u1ec9nh';origin='h\u00ecnh th\u00e0nh t\u1eeb'; regular=[x for x in audit if x['status']=='NAME_COUNT_MATCH']
assert len(audit)==65 and len(regular)==58
for clause in regular:
 matches=by[clause['subject']]; assert len([x for x in matches if x['relation']==parent])==1
 assert {x['fact_id'] for x in matches if x['relation']==origin}==set(clause['origin_ids'])
for number,expected in [(14,3),(18,11),(21,3),(27,3),(29,3),(55,3),(65,3)]:
 root=next(x for x in rows if x['fact_id']==f'S1-1667-{number:03d}-parent'); matches=by[root['subject']]
 assert len([x for x in matches if x['relation']==parent])==1
 assert len([x for x in matches if x['relation']==origin])==expected
counts=collections.Counter((x['label'],x['relation']) for x in rows)
assert counts[('New',parent)]==65 and counts[('New',origin)]==205 and len(rows)==270
decision={'resolution':'1667/NQ-UBTVQH15','extraction_status':'EXTRACTION_COMPLETE','entity_resolution_status':'PARTIAL','benchmark_verification_status':'NOT_SOURCE_WIDE_VERIFIED','coverage':{'new_units':65,'parent_relations':65,'predecessor_mentions':205,'unchanged_units':0,'updated_parent_relations':0,'raw_extracted_triples':270},'evidence':{'regular_clauses':'58 NAME_COUNT_MATCH clauses checked by subject against IDs.','special_clauses':'Seven special clauses 14,18,21,27,29,55,65 checked against signed text and sprint06/nq1667_special_evidence.jsonl.','clause_14':'Three antecedents use legacy IDs; all present.','clause_55':'Signed text says bo dien tich; scope remains unresolved, but all three named predecessor mentions and parent are present.','unchanged':'Signed summary specifies 65 post-reorganization units; all 65 are new in article 1, so none unchanged.','official_resolution':'https://xaydungchinhsach.chinhphu.vn/toan-van-nghi-quyet-so-1667-nq-ubtvqh15-sap-xep-cac-dvhc-cap-xa-cua-tinh-khanh-hoa-nam-2025-119250616200424907.htm'},'limitations':['Extraction counts do not establish individual legal identity, scope, QID, semantic global dedup or C1-C5.','Clause 55 wording and exact effective dates remain unresolved.']}
(w/'nq1667_extraction_decision.json').write_text(json.dumps(decision,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(decision['coverage'])
