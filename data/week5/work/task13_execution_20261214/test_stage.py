import json,pathlib,collections,hashlib
W=pathlib.Path('data/week5'); O=W/'work/task13_execution_20261214';D=W/'delivery_current';S=O/'stage'
read=lambda p:[json.loads(x) for x in p.read_text(encoding='utf8').splitlines() if x]
a=read(D/'candidate_facts_20_fields.jsonl');b=read(S/'candidate_facts_20_fields.jsonl');new=read(O/'new_candidates.jsonl');ev=read(O/'evidence.jsonl');pop=read(S/'popularity_results.jsonl')
assert b[:len(a)]==a and b[len(a):]==new and len(new)==146 and len(ev)==146
assert all(len(x)==20 and x['check_result']=='UNVERIFIED' and x['subject_qid'] is None and x['object_qid'] is None and x['effective_date'] is None for x in new)
assert len({x['fact_id'] for x in b})==len(b) and {x['fact_id'] for x in new}=={x['fact_id'] for x in ev}
assert all(x['quote'] and x['signed_pdf_sha256'] and x['signed_pdf_pages'] for x in ev)
assert len(pop)==1000 and (D/'popularity_results.jsonl').read_bytes()==(S/'popularity_results.jsonl').read_bytes()
r=read(W/'work/task2_deep_batch_20261213/sample_reviews_updated.jsonl');assert collections.Counter(x['verdict'] for x in r)=={'PASS':7,'UNVERIFIED':70}
print('PASS stage:',len(a),'->',len(b),'candidate; 146 evidence; task 2 and popularity unchanged')
