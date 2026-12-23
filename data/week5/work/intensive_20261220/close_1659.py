import collections,json
from pathlib import Path
p=Path('data/week5'); w=p/'work/intensive_20261220'
read=lambda f:[json.loads(s) for s in f.read_text(encoding='utf8').splitlines() if s.strip()]
facts=read(p/'delivery_current/candidate_facts_20_fields.jsonl')
audit=[x for x in read(p/'work/sprint06_20261218/automated_clause_reconciliation.jsonl') if x['resolution']=='1659']
rows=[x for x in facts if x['source_id']=='1' and '1659-nq' in (x['doc_url'] or '')]
by=collections.defaultdict(list)
for row in rows: by[row['subject']].append(row)
regular=[x for x in audit if x['status']=='NAME_COUNT_MATCH']
assert len(audit)==92 and len(regular)==89
parent='thu\u1ed9c c\u1ea5p t\u1ec9nh'; origin='h\u00ecnh th\u00e0nh t\u1eeb'; updated='thu\u1ed9c c\u1ea5p h\u00e0nh ch\u00ednh tr\u1ef1c ti\u1ebfp'
for clause in regular:
 matches=by[clause['subject']]
 assert len([x for x in matches if x['relation']==parent])==1
 assert {x['fact_id'] for x in matches if x['relation']==origin}==set(clause['origin_ids'])
for number,expected in [(57,4),(63,4),(92,0)]:
 special=[x for x in rows if x['fact_id'].startswith(f'S1-1659-{number:03d}-')]
 assert len([x for x in special if x['relation']==parent])==1
 assert len([x for x in special if x['relation']==origin])==expected
counts=collections.Counter((x['label'],x['relation']) for x in rows)
assert counts[('New',parent)]==92 and counts[('New',origin)]==279 and counts[('Updated',updated)]==2
decision={'resolution':'1659/NQ-UBTVQH15','extraction_status':'EXTRACTION_COMPLETE','entity_resolution_status':'PARTIAL','benchmark_verification_status':'NOT_SOURCE_WIDE_VERIFIED','coverage':{'new_units':92,'parent_relations':92,'predecessor_mentions':279,'unchanged_units':2,'updated_parent_relations':2,'raw_extracted_triples':373},'evidence':{'regular_clauses':'89 NAME_COUNT_MATCH clauses checked against candidate IDs by subject, including legacy IDs.','clause_57':'Four predecessor communes/town and one parent row checked against signed clause.','clause_63':'Four predecessor rows; Duy Hoa spellings differ only in placement of the same tone mark.','clause_92':'Hoang Sa parent row present. Named predecessor is a district, outside the assignment old commune predecessor scope.','unchanged':'nq1659_unchanged_evidence.json; Tam Hai and Tan Hiep have two Updated candidates.'},'limitations':['Textual extraction is not entity resolution, semantic dedup, QID or C1-C5 verification.','Scope qualifiers and fact effective dates remain to be verified for individual facts.']}
(w/'nq1659_extraction_decision.json').write_text(json.dumps(decision,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps(decision['coverage']))
