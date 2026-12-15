import collections,json,pathlib
P=pathlib.Path('data/week5/runs/week5_completion_20261212')
def lines(n):
 with (P/n).open(encoding='utf8') as f:return [json.loads(x) for x in f if x.strip()]
def save(n,x):(P/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
r=lines('sample_verification_final.jsonl');pop=lines('popularity_results.jsonl');facts=lines('candidate_facts.jsonl');summ=json.loads((P/'summary.json').read_text(encoding='utf8'))
bytype={}
for x in {z['subject_qid']:z for z in pop}.values():
 t=x['subject_type'];bytype.setdefault(t,collections.Counter())[x['bot_stub']]+=1
save('bot_subject_type_counts.json',{k:dict(v) for k,v in bytype.items()})
before={'C1':15,'C2':71,'C3':5,'C4':74,'C5':48};after=dict(collections.Counter(k for x in r for k,v in x['conditions'].items() if v['status']=='UNKNOWN'))
save('condition_coverage.json',{'before_unknown':before,'after_unknown':after,'sample':len(r),'verdicts':dict(collections.Counter(x['verdict'] for x in r))})
definitions=[
('S1','Việc 1','Nguồn 1: 34 nghị quyết; xã mới, thành phần cũ, cấp trên, xã không sắp xếp và Updated','evidence_closure_20261211/source1_resolutions_coverage.json','PARTIAL','chưa kiểm kê Updated và identity từng xã','đối chiếu nghị quyết, parent T1/T2'),
('S2','Việc 1','Nguồn 2: tỉnh mới, thành phần cũ, ngày thành lập, thủ phủ và lãnh đạo','date_change_log.jsonl','PARTIAL','thủ phủ, lãnh đạo và identity chưa đầy đủ','đối chiếu từng tỉnh'),
('S3','Việc 1','Nguồn 3: tổ chức bộ mới và chức năng của bộ giữ tên','data/week5/runs/prompt04d_20261209','PARTIAL','chưa kiểm kê Updated và chứng cứ toàn bộ','đối chiếu văn bản tổ chức'),
('S4','Việc 1','Nguồn 4: nhân sự bộ trưởng chính thức tại T1/T2','data/week5/runs/prompt05b_20261209','PARTIAL','thiếu quyết định và lịch sử nhân sự','xác minh các endpoint'),
('S5','Việc 1','Nguồn 5: bí thư và chủ tịch UBND tỉnh','evidence_closure_20261211/province_office_coverage.jsonl','PARTIAL','thiếu hồ sơ endpoint/identity tại 68 chức vụ','hoàn thiện ma trận 34 x 2'),
('S6','Việc 1','Nguồn 6: văn hóa thể thao doanh nghiệp trong tối đa hai ngày','data/week5/runs/prompt08a_20261209','PARTIAL','thời gian quét trước chưa tái dựng đầy đủ','không mở rộng khi chưa xác minh ngân sách'),
('S7','Việc 1','Nguồn 7: thực thể mới từ logevents và nguồn gốc','data/week5/runs/prompt09b_20261209','PARTIAL','coverage và statement lịch sử chưa đầy đủ','xác minh đối tượng đã chọn'),
('DEDUP','Việc 1','Số thô, duy nhất, QID cả hai đầu, ngày đến ngày, số sự kiện','summary.json','PARTIAL','trùng ngữ nghĩa, identity QID và sự kiện thiếu','khử trùng bảo toàn provenance'),
('SAMPLE','Việc 2','Tối đa 30 fact ngẫu nhiên mỗi nguồn, seed cố định','sample_verification_final.jsonl','PARTIAL','76 verdict chưa quyết định','giữ mẫu và kiểm tra C1–C5'),
('WILSON','Việc 2','Tỷ lệ, Wilson 95%, projected yield theo nguồn','summary.json','PARTIAL','6 nguồn còn unverified','tính khi mẫu đủ quyết định'),
('POP_SAMPLE','Việc 3','Mẫu 1000, P17/P27/P495 tối đa 20%','popularity_results.jsonl','PARTIAL','identity/redirect lịch sử chưa kiểm tra toàn bộ','xác minh mapping'),
('POP_T1','Việc 3','fact_pop gần T1 trên corpus viwiki đầy đủ','popularity_results.jsonl','BLOCKED','chưa có corpus gần T1 đã kiểm checksum','khảo sát corpus và dựng snapshot'),
('POP_2026','Việc 3','fact_pop 2026 cùng mẫu','popularity_results.jsonl','PARTIAL','22 NA; alias hiện tại','bảo lưu giới hạn'),
('F_R','Việc 3','median quan hệ, gộp loại và F/R','summary.json','BLOCKED','thiếu corpus T1, quy tắc median dương chưa rõ','cần corpus và quyết định'),
('AUX','Việc 3','vi_views, vi_inlinks, sitelinks T1, enwiki views','popularity_results.jsonl','PARTIAL','NA và redirect lịch sử','xác minh từng provenance'),
('SPEARMAN','Việc 3','ma trận 5x5 N và trước/sau bot, so T1/2026','summary.json','PARTIAL','cột fact_pop T1 thiếu; bot unknown','điền sau khi có dữ liệu'),
('BOT','Việc 3','bot local/global và text dưới 1500 tại T1','bot_subject_type_counts.json','PARTIAL','629 subject unknown','truy nguồn lịch sử bot và revision'),
('POPBENCH','Benchmark','VI-POP tối thiểu 600 và giới hạn P17/P27/P495, bot','benchmark_gaps.json','PARTIAL','chưa có câu benchmark verified','kiểm tra ngân hàng câu'),
('TIBENCH','Benchmark','VI-TI tối thiểu 300 câu, 50% N, 150 New, <=60% hành chính','benchmark_gaps.json','PARTIAL','thiếu câu/fact đã kiểm chứng','kiểm tra ngưỡng'),
('UPDBENCH','Benchmark','VI-UPD tối thiểu 200 câu, một hop U, 150 Updated, domain','benchmark_gaps.json','PARTIAL','thiếu fact Updated verified','không cắt VI-UPD'),
('PRODUCT1','Bàn giao','PDF một báo cáo tối đa bốn trang','bao_cao_tuan5.pdf','PARTIAL','nhiều số liệu nghiên cứu chưa thể tính','đối chiếu khi có verdict'),
('PRODUCT2','Bàn giao','Bảng 20 trường cho fact ứng viên','candidate_facts_20_fields.jsonl','PARTIAL','candidate chưa phải verified; provenance ở sidecar','cập nhật khi xác minh'),
('PRODUCT3','Bàn giao','Script đọc fact, in lại bảng như báo cáo','summary.py','PARTIAL','một số chi tiết QID chỉ đúng cú pháp','đối chiếu summary với evidence'),
('PRODUCT4','Bàn giao','1000 fact popularity đầy đủ trường','popularity_results.jsonl','PARTIAL','T1/F-R NA, bot/mapping chưa đủ','bổ sung nguồn')]
save('requirements_checklist.json',[{'requirement_id':i,'task':t,'original_requirement':req,'current_evidence':ev,'status':s,'missing_evidence':m,'action':a,'output_file':ev} for i,t,req,ev,s,m,a in definitions])
print(json.dumps({'sample':len(r),'conditions':after,'dates_unique':summ['date_unique'],'bot_type':{k:dict(v) for k,v in bytype.items()}},ensure_ascii=False))
