import pathlib,shutil,json
W=pathlib.Path('data/week5'); D=W/'delivery_current'; P=W/'work/task2_verdict_closure_20261213'; S=P/'delivery_stage'
if S.exists(): raise SystemExit('stage exists; refusing overwrite')
S.mkdir()
for n in ('candidate_facts_20_fields.jsonl','summary.py','popularity_results.jsonl'): shutil.copy2(D/n,S/n)
f=S/'candidate_facts_20_fields.jsonl'; rows=[json.loads(x) for x in f.read_text(encoding='utf8').splitlines()]
hits=[x for x in rows if x['fact_id']=='S2-03A-UPD-CAOBANG-CHUTICH']; assert len(hits)==1 and hits[0]['source_id']=='2|5'
hits[0]['check_result']='PASS';hits[0]['fail_reason']=None
hits[0]['quote']='QĐ 1257 và 1259 phê chuẩn miễn nhiệm Hoàng Xuân Ánh và bầu Lê Hải Hòa; hiệu lực 24/06/2025.'
hits[0]['doc_url']='https://xaydungchinhsach.chinhphu.vn/danh-sach-chu-tich-pho-chu-tich-ubnd-cac-tinh-thanh-pho-moi-sau-sap-xep-sap-nhap-11925062507103735.htm'
f.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows),encoding='utf8')
s=S/'summary.py'; t=s.read_text(encoding='utf8');old="'task2_c4_20261213'/'sample_reviews_updated.jsonl'";new="'task2_verdict_closure_20261213'/'sample_reviews_updated.jsonl'";assert old in t;t=t.replace(old,new);s.write_text(t,encoding='utf8')
print('stage',S,'rows',len(rows))
