import pathlib
P=pathlib.Path('data/week5/runs/week5_final_sync_20261212')
readme='''# Week 5 final sync — PARTIAL

Bản này đồng bộ 77 lượt mẫu từ evidence_resolution_20261212 vào candidate, không ghi đè các run cũ. Tổng 3 PASS / 0 FAIL / 74 UNVERIFIED; 1 Updated PASS. Hai PASS mới của run trước là S2-03A-UPD-QUANGNINH-CHUTICH (attribution mẫu nguồn 5) và S7-09B-F1-JPN2025-VENUE (nguồn 7). Fact Quảng Ninh có hai nguồn nhưng một ID duy nhất; evidence và conditions theo nguồn được giữ trong candidate_facts.jsonl và sample_reviews_updated.jsonl. Trong bảng đúng 20 trường, nguồn và verdict cần đọc cùng bản mở rộng để thấy toàn bộ attribution.

Đọc trực tiếp các khoản NQ 202 ký số trang 1–4 và đối chiếu riêng 29 fact tỉnh mới–cũ của nguồn 2. Gán mã tạm trong temporary_entity_registry.json, không phải QID. Chỉ C4 được cập nhật; C2 và verdict giữ nguyên. UNKNOWN C1=10, C2=70, C3=4, C4=42, C5=47. Ba Updated còn lại chưa có đủ bằng chứng để PASS. Fact ngày đua F1 giữ UNKNOWN; f1_date_review.json lưu P580/P582/P585 và lịch do F1 công bố.

Bốn sản phẩm: bao_cao_tuan5.pdf (4 trang), candidate_facts_20_fields.jsonl (11.720 fact, 20 trường), summary.py (CLI), popularity_results.jsonl (1.000 fact, không thay đổi). Dữ liệu candidate_facts.jsonl đầy đủ provenance là đầu vào CLI; các universe cũ phải có trong workspace. QID2 trong PDF chỉ là đúng cú pháp; không đồng nghĩa identity đã xác minh. Date trong bảng là trường ngày sẵn có, các ngày cũ chưa xác minh toàn bộ. Số sự kiện NA và dedup ngữ nghĩa chưa đủ bằng chứng.

Từ gốc D:\\MINTQA, chạy tuần tự:
.venv\\Scripts\\python.exe data/week5/runs/week5_final_sync_20261212/review_source2_identities.py
.venv\\Scripts\\python.exe data/week5/runs/week5_final_sync_20261212/add_evidence.py
.venv\\Scripts\\python.exe data/week5/runs/week5_final_sync_20261212/sync.py
.venv\\Scripts\\python.exe data/week5/runs/week5_final_sync_20261212/summary.py
python data/week5/runs/week5_final_sync_20261212/render_report.py
.venv\\Scripts\\python.exe data/week5/runs/week5_final_sync_20261212/summary.py --check-pdf
.venv\\Scripts\\python.exe data/week5/runs/week5_final_sync_20261212/finalize_stats.py
.venv\\Scripts\\python.exe -m pytest data/week5/runs/week5_final_sync_20261212/test_sync.py -q -p no:cacheprovider

CLI cần scipy trong venv và PyMuPDF trong Python hệ thống. Các script đọc run cũ và ghi kết quả trong thư mục này; chưa có checkpoint tăng dần cho 29 C4, chạy lại từ đầu. Mẫu seed/hash và popularity được giữ nguyên. Wilson và projected yield chỉ tính khi toàn bộ lượt mẫu của nguồn đã có verdict; nguồn 6 có 1/1, các nguồn khác vẫn NA. Kết quả theo ba việc: requirements_checklist.json; điều kiện chưa đủ và quyết định cần cô: unresolved_requirements.json, teacher_decisions_needed.md, open_questions.json. Không tuyên bố đã hoàn thiện nguồn 1–5 hoặc VI-UPD; corpus T1, F/R và 629 bot_stub unknown vẫn còn thiếu.
'''
(P/'README.md').write_text(readme,encoding='utf8')
p=pathlib.Path('data/week5/TIEN_DO.md');s=p.read_text(encoding='utf8');marker='## Week 5 final sync — 12/12/2026'
entry='''\n## Week 5 final sync — 12/12/2026

- GATE_WEEK5_TASK1 = PARTIAL; TASK2 = PARTIAL; TASK3 = PARTIAL; WEEK5_FINAL_GATE = PARTIAL. Run data/week5/runs/week5_final_sync_20261212/ đồng bộ 3 PASS, 0 FAIL, 74 UNVERIFIED vào candidate và báo cáo; hai PASS từ run evidence_resolution, không đếm trùng fact Quảng Ninh nguồn 2/5.
- Đọc trực tiếp NQ 202 ký số trang 1–4; đối chiếu riêng 29 lượt New nguồn 2 với khoản và tiền thân, cấp mã VN-NEW tạm, C4 UNKNOWN 71→42. C2 không thay đổi, không kết luận vắng Wikidata chỉ vì có mã tạm. C1=10, C2=70, C3=4, C4=42, C5=47; 1 Updated ID PASS trong mẫu.
- Rà ba Updated còn lại: Cao Bằng, bí thư Quảng Ninh và Bộ Ngoại giao chưa đủ điều kiện; chức quyền Bộ trưởng tách riêng. F1 ngày đua vẫn UNKNOWN: P580/P582 là mốc cuối tuần, P585 vắng; lịch dự kiến và cuộc đua thực tế cần phân xử ngữ nghĩa. Không có revision Wikidata mới trong phiên.
- Bốn sản phẩm tại run: PDF 4 trang, 102/102 dòng; candidate 11.720 ID, 20 trường và bản provenance mở rộng; script; popularity 1.000 fact giữ nguyên SHA. Wilson/yield chỉ nguồn 6 mẫu 1/1; nguồn khác NA. Nguồn 1–5 chưa kiểm kê hết, T1 fact_pop/F-R NA, bot 629 unknown, VI-UPD chưa đủ ngưỡng.
- Test repository 220 passed; 10 test sync passed. Script định danh chạy lại từ đầu, chưa hỗ trợ resume tăng dần. Không sửa DINH_HUONG, không commit/push/reset/clean.
'''
if marker not in s:p.write_text(s+entry,encoding='utf8')
print('notes written')
