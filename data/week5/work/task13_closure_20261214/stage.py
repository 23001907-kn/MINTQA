import json,pathlib,shutil,collections
W=pathlib.Path('data/week5');O=W/'work/task13_closure_20261214';D=W/'delivery_current';S=O/'stage'
if S.exists():raise SystemExit('stage exists')
S.mkdir();[shutil.copy2(D/n,S/n) for n in ['summary.py','candidate_facts_20_fields.jsonl']];shutil.copy2(W/'work/task3_bot_closure_20261214/popularity_results.jsonl',S/'popularity_results.jsonl')
a=[json.loads(s) for s in (S/'candidate_facts_20_fields.jsonl').read_text(encoding='utf8').splitlines()];ad=[json.loads(s) for s in (O/'adjudication_146.jsonl').read_text(encoding='utf8').splitlines()];ids={x['fact_id'] for x in ad if x['classification']=='NEW_UNIQUE'};assert len(ids)==146
for x in a:
 if x['fact_id'] in ids:
  assert x['check_result']=='UNVERIFIED' and x['label']=='New'
  x['fail_reason']={'1':'Duy nhất trong tập nguồn 1 đã đối chiếu theo nghị quyết và khoản; còn kiểm tra liên nguồn, QID, New tại T1 và ngày hiệu lực.'}
assert sum(x['fact_id'] in ids for x in a)==146
(S/'candidate_facts_20_fields.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in a),encoding='utf8')
p=S/'summary.py';s=p.read_text(encoding='utf8');a=" e.insert(3, f\"1.354 tín hiệu: {batch['MATCHED_EXISTING']} khớp cũ; {batch['MISSING_FACT']} + {len(read(WEEK5/'work'/'task13_execution_20261214'/'new_candidates.jsonl'))} bổ sung tạm từ NQ 1656;\")";b=" e.insert(4, f\"  {batch['UNRESOLVED']} chưa chốt dedup; {len(read(WEEK5/'work'/'task13_execution_20261214'/'new_candidates.jsonl'))} đã trích, QID và New còn chờ.\")"
assert a in s and b in s
s=s.replace(a," e.insert(3, f\"NQ 1656: {sum(x['classification']=='NEW_UNIQUE' for x in read(WEEK5/'work'/'task13_closure_20261214'/'adjudication_146.jsonl'))} quan hệ duy nhất trong tập nguồn 1 đã đối chiếu;\")")
s=s.replace(b," e.insert(4, '  QID, New tại T1 và khử trùng xuyên nguồn còn chờ.')")
p.write_text(s,encoding='utf8');print('staged',len(a) if isinstance(a,list) else len(ids),'candidate updates')
