import datetime,json,pathlib
P=pathlib.Path('data/week5/runs/label_verification_20261212')
def read(n):return [json.loads(x) for x in (P/n).read_text(encoding='utf8').splitlines() if x]
def write(n,x):
 with (P/n).open('w',encoding='utf8') as f:
  for row in x:f.write(json.dumps(row,ensure_ascii=False)+'\n')
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
refs={
'S3-04A-NNMT-01':('https://xaydungchinhsach.chinhphu.vn/trien-khai-de-an-thanh-lap-bo-nong-nghiep-va-moi-truong-119250220121252904.htm','Mục hợp nhất: tên hai bộ tiền nhiệm và bộ mới; hoạt động dự kiến 01/03/2025.'),
'S3-04A-NNMT-02':('https://xaydungchinhsach.chinhphu.vn/trien-khai-de-an-thanh-lap-bo-nong-nghiep-va-moi-truong-119250220121252904.htm','Mục hợp nhất: tên hai bộ tiền nhiệm và bộ mới; hoạt động dự kiến 01/03/2025.'),
'S2-03A-UPD-CAOBANG-CHUTICH':('https://xaydungchinhsach.chinhphu.vn/danh-sach-chu-tich-pho-chu-tich-ubnd-cac-tinh-thanh-pho-moi-sau-sap-xep-sap-nhap-11925062507103735.htm','Đoạn 1259/QĐ-TTg phê chuẩn Lê Hải Hòa, quyết định hiệu lực 24/06/2025; 1257/QĐ-TTg miễn nhiệm Hoàng Xuân Ánh.'),
's4-05b-foreign-001':('https://xaydungchinhsach.chinhphu.vn/quoc-hoi-phe-chuan-bo-nhiem-3-bo-truong-119251025120404935.htm','Quốc hội phê chuẩn bổ nhiệm Lê Hoài Trung ngày 25/10; bài nêu phê chuẩn miễn nhiệm Bùi Thanh Sơn ngày 24/10.'),
'S7-09B-F1-JPN2025-DATE':('https://www.formula1.com/en/results/2025/races','Bảng kết quả F1 chính thức ghi chặng Japan ngày 06/04/2025.'),
'S7-09B-F1-JPN2025-VENUE':('https://www.formula1.com/en/results/2025/races/1256/japan/race-result','Kết quả F1 chính thức ghi Suzuka Circuit, Suzuka.')}
final=read('sample_verification_final.jsonl'); docs=read('official_document_evidence.jsonl');logs=read('verification_execution_log.jsonl')
for r in final:
 if r['fact_id'] in refs:
  u,observation=refs[r['fact_id']];r['independent_source_check']={'url':u,'observation':observation,'method':'Open primary source in web tool; inspect relevant passage','checked_at_utc':now,'scope':'Supports listed observation; does not independently settle remaining conditions.'}
for d in docs:
 if d['fact_id'] in refs:
  u,observation=refs[d['fact_id']];d['independent_source_check']={'url':u,'observation':observation,'checked_at_utc':now}
for r in final:
 if r['fact_id'] in refs:
  logs.append({'fact_id':r['fact_id'],'source_id':r['source_id'],'checked_at_utc':now,'verifier':'Codex agent','operation':'open_primary_source_with_web_tool','url':refs[r['fact_id']][0],'result':'relevant passage inspected','human_verified':False})
logs.extend([{'checked_at_utc':now,'operation':'wikidata_history_probe','request_count':1,'http_status':None,'result':'Windows sandbox WinError 10013','note':'initial test request; no saved response'},{'checked_at_utc':now,'operation':'wikidata_history_probe','request_count':1,'http_status':200,'response_bytes':3420,'result':'authorized request succeeded; content already present in cached revision','qid':'Q128426003','revision_id':2281058729,'note':'connectivity probe only; retained prior cache as evidentiary source'}])
write('sample_verification_final.jsonl',final);write('official_document_evidence.jsonl',docs);write('verification_execution_log.jsonl',logs);write('unverified_remaining.jsonl',[r for r in final if r['verdict']=='UNVERIFIED'])
print('independent source checks',sum('independent_source_check' in r for r in final),'unique facts',len({r['fact_id'] for r in final if 'independent_source_check' in r}))
