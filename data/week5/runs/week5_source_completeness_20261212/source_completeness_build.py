import pathlib,json,shutil,csv,re,collections,hashlib
B=pathlib.Path('data/week5/runs/week5_targeted_completion_20261212');P=pathlib.Path('data/week5/runs/week5_source_completeness_20261212');P.mkdir(exist_ok=False)
for n in ['summary.py','base_summary.py','render_report.py','benchmark_gaps.json','popularity_results.jsonl','sample_reviews_updated.jsonl']:
 shutil.copy2(B/n,P/n)
clauses={int(x['clause']):x for x in csv.DictReader(open('data/week5/work/source1_clauses.csv',encoding='utf-8-sig')) if x['resolution']=='1655'}
# Each ordered subject/object and its contribution was read from the signed PDF, pages 4 and 5.
objects={
34:[('thị trấn Cái Nước','toàn bộ'),('xã Trần Thới','toàn bộ'),('xã Đông Hưng','phần còn lại khoản 32'),('xã Đông Thới','phần còn lại khoản 32'),('xã Tân Hưng Đông','phần còn lại khoản 33')],
61:[('Phường 8 (thành phố Cà Mau)','toàn bộ'),('xã Lý Văn Lâm','toàn bộ'),('xã Lợi An','phần còn lại khoản 19 và 31')],
62:[('Phường 5 (thành phố Cà Mau)','toàn bộ'),('phường Tân Thành','toàn bộ'),('xã Tân Thành','toàn bộ'),('Phường 7 (thành phố Cà Mau)','một phần'),('Phường 6 (thành phố Cà Mau)','một phần'),('xã Định Bình','một phần'),('xã Tắc Vân','một phần')],
63:[('xã Hòa Tân','toàn bộ'),('xã Hòa Thành','toàn bộ'),('Phường 7 (thành phố Cà Mau)','phần còn lại khoản 62'),('Phường 6 (thành phố Cà Mau)','phần còn lại khoản 62'),('xã Định Bình','phần còn lại khoản 62'),('xã Tắc Vân','phần còn lại khoản 62')]}
assert sum(map(len,objects.values()))==21
raw=[json.loads(x) for x in (B/'source1_new_updated.jsonl').read_text(encoding='utf8').splitlines()]
existing=[json.loads(x) for x in (B/'candidate_facts.jsonl').read_text(encoding='utf8').splitlines()]
for clause in objects:
 assert not any(x['relation']=='hình thành từ' and ('Cà Mau' in x['subject']) and clauses[clause]['subject_candidate'].casefold() in x['subject'].casefold() for x in existing)
facts=[];src='https://congbaocdn.chinhphu.vn/CongBaoCP/CongBao/2025/6/45107/56815-1-801-802.pdf'
for c,units in objects.items():
 p=4 if c==34 else 5
 for i,(obj,scope) in enumerate(units,1):
  fid=f'S1-1655-{c:03}-origin-sourcecheck-{i:02}';r=clauses[c]
  f={'fact_id':fid,'source_id':'1','source_ids':['1'],'domain':'hành chính','label':'New','subject':r['subject_candidate']+' (Cà Mau, mới 2025)','subject_qid':None,'relation':'hình thành từ','object':obj+' (trước sắp xếp; cần định danh)','object_qid':None,'old_value':None,'intermediate_values':None,'effective_date':'2025-06-16','passed_date':'2025-06-16','doc_url':src,'quote':r['quote'],'access_date':'2026-12-12','label_source':'official_doc','in_sample':False,'check_result':'UNVERIFIED','fail_reason':None,'checks_by_source':{},'input_universe':'source1 signed PDF 1655 extraction; not in frozen sample','original_fact':{'scope':scope,'resolution_effective_date':'2025-06-16','operation_date':'2025-07-01','caveat':'New chỉ là nhãn ứng viên; chưa xác minh statement tại T1, danh tính và khử trùng ngữ nghĩa. Cấp phường và xã cùng tên là thực thể khác nhau.'},'provenance':[{'source':'signed_resolution','path':'data/week5/runs/prompt02a_20261208/signed_resolutions/1655.pdf','article':1,'clause':c,'page':p,'scope':scope,'document_effective_date':'2025-06-16','operation_date':'2025-07-01'}]}
  facts.append(f)
assert len(facts)==21 and len({x['fact_id'] for x in facts})==21
# Existing transcript has an extra word in clause 34 and mistakenly omits the same-name old xã Tân Thành in clause 62.
# Preserve source evidence from PDF rather than treating copied text as an exact verbatim quote.
for f in facts:
 if f['provenance'][0]['clause']==34: assert 'xã xã Đông Hưng' in f['quote']
 if f['provenance'][0]['clause']==62:
  q=f['quote']
  assert 'phường Tân Thành, xã Tân Thành' in q
raw.extend({'fact':f} for f in facts)
with (P/'source1_new_updated.jsonl').open('w',encoding='utf8',newline='\n') as o:
 for x in raw:o.write(json.dumps(x,ensure_ascii=False)+'\n')
with (P/'candidate_facts.jsonl').open('w',encoding='utf8',newline='\n') as o:
 for x in existing+facts:o.write(json.dumps(x,ensure_ascii=False)+'\n')
fields='fact_id source_id domain relation label subject subject_qid object object_qid old_value effective_date passed_date doc_url intermediate_values quote access_date label_source in_sample check_result fail_reason'.split()
with (P/'candidate_facts_20_fields.jsonl').open('w',encoding='utf8',newline='\n') as o:
 for x in existing+facts:o.write(json.dumps({k:x.get(k) for k in fields},ensure_ascii=False)+'\n')
s=(P/'summary.py').read_text(encoding='utf8').replace('Nguon 1: them 2 Updated tam; 34 van ban chua kiem ke day du.','Nguon 1: them 21 New tam; 34 van ban chua kiem ke day du.')
(P/'summary.py').write_text(s,encoding='utf8')
exp=[2,2,3,2,2,4,2,4,3,3,2,3,3,2,2,3,2,2,6,2,3,3,3,5,3,3,2,3,2,3,4,4,3,5,3,3,2,2,2,2,3,2,2,2,3,3,3,2,2,2,2,2,2,3,5,2,3,4,3,5,3,7,6]
assert len(exp)==63 and sum(exp)==185
old=collections.Counter()
for r in existing:
 m=re.match(r'^(?:S1-)?1655-(?:1-)?(\d{3})',r['fact_id'],re.I)
 if m and r['relation']=='hình thành từ':old[int(m.group(1))]+=1
audit=[]
for i in range(1,64):
 got=old[i]+len(objects.get(i,[]))
 audit.append({'clause':i,'new_unit':clauses[i]['subject_candidate'],'expected_origin_count_pdf_manual':exp[i-1],'candidate_origin_count':got,'delta':got-exp[i-1],'status':'COUNT_MATCH_ONLY; identities, semantic duplicates and qualifiers not comprehensively audited'})
(P/'resolution1655_counts.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps({'added':len(facts),'expected_origins':sum(exp),'extracted_origins':sum(old.values())+len(facts),'count_mismatches':[x for x in audit if x['delta']]},ensure_ascii=False))
