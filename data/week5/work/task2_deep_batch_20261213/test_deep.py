import pathlib,json,hashlib,collections
W=pathlib.Path('data/week5');P=W/'work/task2_deep_batch_20261213';a=[json.loads(x) for x in (W/'work/task2_batch_resolution_20261213/sample_reviews_updated.jsonl').read_text(encoding='utf8').splitlines()];b=[json.loads(x) for x in (P/'sample_reviews_updated.jsonl').read_text(encoding='utf8').splitlines()]
assert len(a)==len(b)==77 and [(x['source_id'],x['fact_id']) for x in a]==[(x['source_id'],x['fact_id']) for x in b]
assert all(x['verdict']==y['verdict'] for x,y in zip(a,b))
c4=[y for x,y in zip(a,b) if x['conditions']['C4']['status']=='UNKNOWN' and y['conditions']['C4']['status']=='PASS'];assert len(c4)==18
for x in c4:
 e=x['conditions']['C4']['evidence'];assert not e['is_wikidata_qid'] and e['subject_temp_id']!=e['object_temp_id'] and hashlib.sha256(pathlib.Path(e['pdf_path']).read_bytes()).hexdigest()==e['pdf_sha256']
c5=[y for x,y in zip(a,b) if x['conditions']['C5']['status']=='UNKNOWN' and y['conditions']['C5']['status']=='PASS'];assert len(c5)==1 and c5[0]['fact_id']=='S1-1662-061-origin-1'
e=c5[0]['conditions']['C5']['evidence'];assert len(e['answer_set'])==1 and e['answer'].lower() not in e['question'].lower()
assert sum(x['conditions']['C5'].get('review_status')=='PENDING_TEACHER_DECISION' for x in b)==5
m=[json.loads(x) for x in (P/'verification_matrix.jsonl').read_text(encoding='utf8').splitlines()];assert len(m)==70
facts=[json.loads(x) for x in (P/'delivery_stage/candidate_facts_20_fields.jsonl').read_text(encoding='utf8').splitlines()];assert len(facts)==12065 and all(len(x)==20 for x in facts)
assert hashlib.sha256((P/'delivery_stage/popularity_results.jsonl').read_bytes()).digest()==hashlib.sha256((W/'delivery_current/popularity_results.jsonl').read_bytes()).digest()
print('PASS: 77 mẫu, 18 C4, 1 C5, 5 chờ cô, matrix 70, schema 20, popularity nguyên')
