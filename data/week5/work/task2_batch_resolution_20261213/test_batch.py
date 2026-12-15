import pathlib,json,collections,hashlib
W=pathlib.Path('data/week5');P=W/'work/task2_batch_resolution_20261213';old=[json.loads(x) for x in (W/'work/task2_closure_round2_20261213/sample_reviews_updated.jsonl').read_text(encoding='utf8').splitlines()];new=[json.loads(x) for x in (P/'sample_reviews_updated.jsonl').read_text(encoding='utf8').splitlines()]
assert len(old)==len(new)==77 and [(x['source_id'],x['fact_id']) for x in old]==[(x['source_id'],x['fact_id']) for x in new]
assert all(a['verdict']==b['verdict'] for a,b in zip(old,new))
changed=[(a,b) for a,b in zip(old,new) if a['conditions']['C4']['status']!=b['conditions']['C4']['status']];assert len(changed)==9
for a,b in changed:
 e=b['conditions']['C4']['evidence'];assert a['conditions']['C4']['status']=='UNKNOWN' and b['conditions']['C4']['status']=='PASS' and e['subject_temp_id']!=e['object_temp_id'] and e['is_wikidata_qid'] is False
 assert hashlib.sha256(pathlib.Path(e['pdf_path']).read_bytes()).hexdigest()==e['pdf_sha256']
assert sum(x['conditions']['C5'].get('review_status')=='PENDING_TEACHER_DECISION' for x in new)==5
rev=[json.loads(x) for x in (P/'revision_audit.jsonl').read_text(encoding='utf8').splitlines()];assert len(rev)==18 and all(r['timestamp']<='2024-12-31T16:59:59Z' and not r['qid_identity_verified'] for r in rev)
facts=[json.loads(x) for x in (P/'delivery_stage/candidate_facts_20_fields.jsonl').read_text(encoding='utf8').splitlines()];assert len(facts)==12065 and all(len(x)==20 for x in facts)
for a,b in changed:
 f=next(x for x in facts if x['fact_id']==b['fact_id']);assert f['check_result']=='UNVERIFIED' and 'C4' not in f['fail_reason']['1']
assert hashlib.sha256((P/'delivery_stage/popularity_results.jsonl').read_bytes()).digest()==hashlib.sha256((W/'delivery_current/popularity_results.jsonl').read_bytes()).digest()
print('PASS: 77 visits; 9 PDF-based identity updates; pending C5 preserved; 18 cached revisions; 20 fields; popularity unchanged')
