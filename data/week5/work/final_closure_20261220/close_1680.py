import collections,json
from pathlib import Path
p=Path('data/week5');w=p/'work/final_closure_20261220';read=lambda f:[json.loads(s) for s in f.read_text(encoding='utf8').splitlines() if s.strip()]
facts=read(p/'delivery_current/candidate_facts_20_fields.jsonl');audit=[x for x in read(p/'work/sprint06_20261218/automated_clause_reconciliation.jsonl') if x['resolution']=='1680'];rows=[x for x in facts if x['source_id']=='1' and x['fact_id'].startswith(('S1-1680-','1680-1-'))];by=collections.defaultdict(list)
for row in rows:by[row['subject']].append(row)
parent='thu\u1ed9c c\u1ea5p t\u1ec9nh';origin='h\u00ecnh th\u00e0nh t\u1eeb';regular=[x for x in audit if x['status']=='NAME_COUNT_MATCH'];assert len(audit)==77 and len(regular)==76
for z in regular:
 matches=by[z['subject']];assert len([x for x in matches if x['relation']==parent])==1;assert {x['fact_id'] for x in matches if x['relation']==origin}==set(z['origin_ids'])
special=by[next(x['subject'] for x in rows if x['fact_id']=='S1-1680-077-parent')];assert len(special)==1
assert len(rows)==341 and len([x for x in rows if x['relation']==origin])==263
c={'new_units':77,'parent_relations':77,'predecessor_mentions':263,'unchanged_units':1,'updated_parent_relations':1,'raw_extracted_triples':341}
d={'resolution':'1680/NQ-UBTVQH15','extraction_status':'EXTRACTION_COMPLETE','entity_resolution_status':'PARTIAL','benchmark_verification_status':'NOT_SOURCE_WIDE_VERIFIED','coverage':c,'evidence':{'regular_clauses':'76 NAME_COUNT_MATCH clauses checked against candidate IDs by subject.','clause_77':'Con Co parent; district predecessor is outside old-commune scope and district had no commune-level subdivision.','unchanged':'nq1680_updated_evidence.json; Tan Thanh established in Minh Hoa before T1, retained under Quang Tri in 2025.','official':'https://congbaocdn.chinhphu.vn/CongBaoCP/CongBao/2025/6/45132/56863-1-805-806.pdf#page=31'},'limitations':['Extraction is not global entity dedup, QID or C1-C5 verification.','Exact fact effective dates remain to be verified.']}
(w/'nq1680_extraction_decision.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(c)
