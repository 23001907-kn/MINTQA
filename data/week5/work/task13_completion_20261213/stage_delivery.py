import json,pathlib,shutil,unicodedata,collections
W=pathlib.Path('data/week5'); D=W/'delivery_current';P=W/'work/task13_completion_20261213';S=P/'delivery_stage'
if S.exists():raise SystemExit('Stage exists; refusing overwrite')
S.mkdir(parents=True)
for n in ('candidate_facts_20_fields.jsonl','summary.py'):shutil.copy2(D/n,S/n)
shutil.copy2(W/'work/task3_bot_batch_20261213/popularity_results.jsonl',S/'popularity_results.jsonl')
f=S/'candidate_facts_20_fields.jsonl';a=[json.loads(x) for x in f.read_text(encoding='utf8').splitlines()]
new=[json.loads(x) for x in (W/'work/task1_source25_hanoi_20261213/candidates.jsonl').read_text(encoding='utf8').splitlines()]
norm=lambda s:''.join(c for c in unicodedata.normalize('NFD',str(s).lower()) if unicodedata.category(c)!='Mn')
for x in new:
 assert len(x)==20 and x['fact_id'] not in {r['fact_id'] for r in a}
 assert not any(norm(r['object'])==norm(x['object']) and ('ha noi' in norm(r['subject']) or r['subject_qid']=='Q1858') and r['relation']==x['relation'] for r in a)
 x['fail_reason']={'5':'Cần xác minh QID, ngày hiệu lực cụ thể, tính đầy đủ giá trị trung gian và loại trùng ngữ nghĩa; không thuộc mẫu chính thức.'}
 a.append(x)
assert len(a)==12067 and all(len(x)==20 for x in a) and len({x['fact_id'] for x in a})==len(a)
f.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in a),encoding='utf8')
s=S/'summary.py';t=s.read_text(encoding='utf8')
t=t.replace('• Dump 2026-03-01 đã tải, quét chưa xong; không phải T1.','• Dump 2022-05-01: đang tải; chỉ thử một phần, chưa phải fact_pop.')
t=t.replace('Dump dự phòng chưa quét xong; F/R và Spearman: NA.','Dump 2022 tải dở; F/R và Spearman lịch sử–2026: NA.')
s.write_text(t,encoding='utf8')
print('stage candidates',len(a),'labels',dict(collections.Counter(x['label'] for x in a)))
