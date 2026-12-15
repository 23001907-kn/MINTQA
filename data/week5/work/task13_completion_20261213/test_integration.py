import json,pathlib,hashlib,collections
W=pathlib.Path('data/week5');P=W/'work/task13_completion_20261213';S=P/'delivery_stage';prev=[json.loads(x) for x in (W/'delivery_current/candidate_facts_20_fields.jsonl').read_text(encoding='utf8').splitlines()];cur=[json.loads(x) for x in (S/'candidate_facts_20_fields.jsonl').read_text(encoding='utf8').splitlines()]
assert len(cur)==12067 and all(len(x)==20 for x in cur) and cur[:len(prev)]==prev
assert {x['fact_id'] for x in cur[len(prev):]}=={'S5-2025-HANOI-BITHU','S5-2025-HANOI-CHUTICH'}
assert all(x['label']=='Updated' and x['check_result']=='UNVERIFIED' and x['subject_qid'] is None and x['object_qid'] is None and x['effective_date'] is None for x in cur[len(prev):])
assert cur[-1]['intermediate_values'][0]['value']=='Nguyễn Đức Trung'
oldp=[json.loads(x) for x in (W/'delivery_current/popularity_results.jsonl').read_text(encoding='utf8').splitlines()];newp=[json.loads(x) for x in (S/'popularity_results.jsonl').read_text(encoding='utf8').splitlines()]
assert len(oldp)==len(newp)==1000
diff=[(a,b) for a,b in zip(oldp,newp) if a!=b];assert len(diff)==3 and {a['subject_qid'] for a,b in diff}=={'Q10807037','Q10807067'}
assert all(a['bot_stub']=='unknown' and b['bot_stub']=='false' for a,b in diff)
reviews=[json.loads(x) for x in (W/'work/task2_deep_batch_20261213/sample_reviews_updated.jsonl').read_text(encoding='utf8').splitlines()]
assert len(reviews)==77 and collections.Counter(x['verdict'] for x in reviews)=={'PASS':7,'UNVERIFIED':70}
p=W/'work/task3_historical_probe_20261213/stream_preview.json';h=json.loads(p.read_text(encoding='utf8'));assert h['valid_articles']==100 and not h['eof'] and h['fact_pop_historical_official'] is None
print('PASS: 2 candidates, 3 bot facts, preserved task2, preview nonofficial')
