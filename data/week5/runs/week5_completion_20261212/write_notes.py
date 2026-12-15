import pathlib,json
p=pathlib.Path('data/week5/runs/week5_completion_20261212')
questions=[
('Corpus gần T1','fact_pop T1, F/R, Spearman','Chưa có corpus đầy đủ đã kiểm checksum','Dùng snapshot cũ nhất tải được và ghi ngày; hoặc dựng từ lịch sử đủ segment','Ưu tiên snapshot cũ nhất hợp lệ theo PDF','Mọi giá trị T1 và F/R vẫn NA.'),
('Statement vắng với thực thể thiếu QID','C2 New','VN-NEW không chứng minh absence','Tra lịch sử các item tương đương; hoặc xây quy trình thẩm định absence được duyệt','Tìm item tương đương và lưu bằng chứng trước khi kết luận','Chưa kết luận nhiều mẫu New.'),
('F/R khi median dương','F/R','Chưa thấy quy tắc cho đúng bằng median','Gán bằng median vào F; hoặc vào R','Xin quyết định quy tắc gốc','Không tự gán nhãn.'),
('Hợp nhất nhiều bộ','Updated tổ chức','Updated chỉ một giá trị tại mỗi mốc','Chọn quan hệ một giá trị có căn cứ; hoặc xem như các fact New đa trị','Xác minh ngữ nghĩa quan hệ trước khi phân loại','Thiếu fact Updated tổ chức.'),
('Ngày pháp lý và hoạt động','Nguồn 1–3','Văn bản có hiệu lực và đơn vị hoạt động ở hai mốc','Ghi ngày hiệu lực văn bản làm effective_date và ngày hoạt động riêng; hoặc dùng ngày sự kiện ở trường khác','Theo PDF: effective_date là ngày văn bản có hiệu lực, lưu hoạt động riêng','Cần phân biệt khi diễn giải sự kiện.'),
('Câu nhiều đáp án','C5','Một chủ thể có thể có nhiều đơn vị tiền thân','Thêm ngữ cảnh hợp lệ; hoặc loại câu không đơn đáp án','Chỉ chấp nhận khi ngữ cảnh dẫn đến một đáp án','Giảm số câu có thể dùng.'),
('Thiếu Updated VI-UPD','VI-UPD','Chưa đủ fact Updated đã kiểm chứng','Mở thêm nguồn chính thức; hoặc xin điều chỉnh lịch','Mở nguồn và kiểm chứng, không cắt tập','Chưa đo đạt ngưỡng 150 fact.'),
('Bot unknown','bot_stub và Spearman','Thiếu lịch sử người tạo/quyền hoặc text T1','Tiếp tục tra cứu; hoặc báo bounds/phân tích độ nhạy','Giữ unknown, không coi false','Không kết luận ảnh hưởng bot bằng 0.')]
(p/'open_questions.json').write_text(json.dumps([{'question':a,'affected':b,'evidence':c,'options':d,'proposal':e,'impact':f} for a,b,c,d,e,f in questions],ensure_ascii=False,indent=2)+'\n',encoding='utf8')
readme='''# Week 5 completion — PARTIAL

Bản dẫn xuất không ghi đè run cũ. Nguồn 2: 52 fact được điền effective_date=2025-06-12 theo Điều 2 khoản 1 Nghị quyết 202/2025/QH15, sau khi kiểm mã khoản, tên và trạng thái đối chiếu signed PDF của run cũ. Đây là ngày hiệu lực văn bản theo quy ước của cô; 2025-07-01 là ngày chính quyền mới hoạt động, được lưu riêng. Không tự khẳng định đó là ngày sự kiện theo mọi định nghĩa. Bản signed PDF đã tải và đọc trang 4–5; date_change_log.jsonl ghi từng ID.

Hai lượt Quảng Ninh có C1 UNKNOWN→PASS; verdict vẫn UNVERIFIED vì C3/C4/C5 chưa đủ. Tổng 77 lượt: 1 PASS, 0 FAIL, 76 UNVERIFIED. Chưa hoàn thành kiểm chứng 76 lượt hoặc kiểm kê nguồn 1–5. QID2 trong PDF chỉ là cú pháp, chưa phải identity đã xác minh; các ngày cũ khác chưa xác minh toàn bộ. Event count và dedup ngữ nghĩa chưa xác định.

Bốn sản phẩm: bao_cao_tuan5.pdf (4 trang), candidate_facts_20_fields.jsonl (11.720 dòng, 20 trường), summary.py, popularity_results.jsonl (1.000 dòng). candidate_facts.jsonl là dữ liệu mở rộng giữ provenance và dùng cho CLI. Hai attribution nguồn 2/5 không nhân đôi ID trong tổng. T1 fact_pop, F/R và các ô rho liên quan vẫn NA; 629 chủ thể bot unknown.

Từ gốc D:\\MINTQA chạy theo thứ tự: .venv\\Scripts\\python.exe data/week5/runs/week5_completion_20261212/apply_evidence.py; .venv\\Scripts\\python.exe data/week5/runs/week5_completion_20261212/summary.py; python data/week5/runs/week5_completion_20261212/render_report.py; .venv\\Scripts\\python.exe data/week5/runs/week5_completion_20261212/summary.py --check-pdf; .venv\\Scripts\\python.exe data/week5/runs/week5_completion_20261212/derive_checks.py. Kiểm thử: .venv\\Scripts\\python.exe -m pytest data/week5/runs/week5_completion_20261212/test_completion.py -q -p no:cacheprovider. CLI cần các universe cũ, scipy trong venv và PyMuPDF trong Python hệ thống. Timestamp thay đổi khi apply lại.

Chưa có resume tăng dần: script chạy lại từ đầu với file tạm và thay thế nguyên tử, không viết vào run cũ. Xem requirements_checklist.json, open_questions.json, condition_coverage.json, condition_change_log.jsonl, date_change_log.jsonl và request_log.json. Chưa tải corpus mới hoặc truy thêm Wikidata history/bot.
'''
(p/'README.md').write_text(readme,encoding='utf8')
progress=pathlib.Path('data/week5/TIEN_DO.md')
s=progress.read_text(encoding='utf8'); marker='\n## Week 5 completion ? 12/12/2026\n'; assert marker in s
entry='''\n## Week 5 completion — 12/12/2026

- GATE_WEEK5_TASK1 = PARTIAL; TASK2 = PARTIAL; TASK3 = PARTIAL; WEEK5_FINAL_GATE = PARTIAL. Run data/week5/runs/week5_completion_20261212/, không sửa DINH_HUONG. Đã đọc đủ PDF giao việc 7 trang.
- Nghị quyết 202 ký số Điều 2 khoản 1 hiệu lực khi thông qua ngày 12/06/2025, khoản 2 quy định chính quyền mới hoạt động từ 01/07/2025. Theo quy ước ngày hiệu lực văn bản, 52 fact New nguồn 2 được điền 12/06 sau so khoản, tên và provenance đối chiếu signed PDF của run trước; log từng ID, ngày hoạt động tách riêng. Tổng 57 ID có trường ngày, 59 attribution; các ngày cũ khác chưa xác minh hết.
- Trực tiếp tải và đọc hai Quyết định 1608/QĐ-TTg và 2129/QĐ-TTg ký số trang 1; đọc bài Chính phủ về Quyết định 2568. Hai lượt nguồn 5 C1 UNKNOWN→PASS, verdict vẫn UNVERIFIED. 77 lượt: 1 PASS/0 FAIL/76 UNVERIFIED; UNKNOWN C1 13, C2 71, C3 5, C4 74, C5 48. Chưa hoàn thành kiểm chứng độc lập mọi fact.
- Bàn giao PDF 4 trang đối chiếu 100/100 dòng, candidate 11.720 dòng đúng 20 trường và bản mở rộng provenance, script, popularity 1.000 dòng. T1 fact_pop/F-R NA; 2026 978 số/22 NA; bot 0 true/13 false/629 unknown. VI-POP/TI/UPD và mục 9 chưa chứng minh đạt. Không bổ sung corpus hoặc bot/Wikidata history trong run này.
- Kiểm thử: 220 repository passed, 7 test run passed. Script chạy lại từ đầu, không hỗ trợ resume tăng dần. Còn thiếu kiểm kê nguồn 1–5, 76 verdict, corpus T1, bot, semantic dedup, verified QID và benchmark. Không commit/push/reset/clean.
'''
progress.write_text(s[:s.index(marker)]+entry,encoding='utf8')
