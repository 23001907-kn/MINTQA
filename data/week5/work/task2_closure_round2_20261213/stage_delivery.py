import pathlib,shutil,json
W=pathlib.Path('data/week5');D=W/'delivery_current';P=W/'work/task2_closure_round2_20261213';S=P/'delivery_stage'
if S.exists():raise SystemExit('stage already exists')
S.mkdir()
for n in ('candidate_facts_20_fields.jsonl','summary.py','popularity_results.jsonl'):shutil.copy2(D/n,S/n)
f=S/'candidate_facts_20_fields.jsonl';a=[json.loads(x) for x in f.read_text(encoding='utf8').splitlines()]
updates={'S5-06A-UPD-QUANGNINH-BITHU','s4-05b-foreign-001'};seen=set()
for r in a:
 if r['fact_id'] not in updates:continue
 seen.add(r['fact_id']);r['check_result']='PASS';r['fail_reason']=None
 if r['fact_id']=='s4-05b-foreign-001':
  r['intermediate_values']=[{'value':'Lê Hoài Trung','role':'quyền Bộ trưởng Ngoại giao','start_date':'2025-08-29','not_official_minister':True,'source_url':'https://baochinhphu.vn/ong-le-hoai-trung-duoc-giao-quyen-bo-truong-bo-ngoai-giao-102250830190901108.htm'}]
  r['doc_url']='https://xaydungchinhsach.chinhphu.vn/tieu-su-dong-chi-le-hoai-trung-bo-truong-bo-ngoai-giao-11925102514533108.htm'
  r['quote']='Ngày 25/10/2025, Thủ tướng trao quyết định Chủ tịch nước bổ nhiệm Lê Hoài Trung làm Bộ trưởng Ngoại giao.'
 else:
  r['quote']='Quyết định 2568-QĐNS/TW ngày 28/11/2025 chỉ định Quản Minh Cường giữ chức Bí thư Tỉnh ủy Quảng Ninh.'
assert seen==updates and len(a)==12065 and all(len(x)==20 for x in a)
f.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in a),encoding='utf8')
s=S/'summary.py';t=s.read_text(encoding='utf8');old="'task2_verdict_closure_20261213'/'sample_reviews_updated.jsonl'";new="'task2_closure_round2_20261213'/'sample_reviews_updated.jsonl'";assert old in t;s.write_text(t.replace(old,new),encoding='utf8')
print('staged',len(a),'updated',sorted(seen))
