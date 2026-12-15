# Week 5 completion — PARTIAL

Bản dẫn xuất không ghi đè run cũ. Nguồn 2: 52 fact được điền effective_date=2025-06-12 theo Điều 2 khoản 1 Nghị quyết 202/2025/QH15, sau khi kiểm mã khoản, tên và trạng thái đối chiếu signed PDF của run cũ. Đây là ngày hiệu lực văn bản theo quy ước của cô; 2025-07-01 là ngày chính quyền mới hoạt động, được lưu riêng. Không tự khẳng định đó là ngày sự kiện theo mọi định nghĩa. Bản signed PDF đã tải và đọc trang 4–5; date_change_log.jsonl ghi từng ID.

Hai lượt Quảng Ninh có C1 UNKNOWN→PASS; verdict vẫn UNVERIFIED vì C3/C4/C5 chưa đủ. Tổng 77 lượt: 1 PASS, 0 FAIL, 76 UNVERIFIED. Chưa hoàn thành kiểm chứng 76 lượt hoặc kiểm kê nguồn 1–5. QID2 trong PDF chỉ là cú pháp, chưa phải identity đã xác minh; các ngày cũ khác chưa xác minh toàn bộ. Event count và dedup ngữ nghĩa chưa xác định.

Bốn sản phẩm: bao_cao_tuan5.pdf (4 trang), candidate_facts_20_fields.jsonl (11.720 dòng, 20 trường), summary.py, popularity_results.jsonl (1.000 dòng). candidate_facts.jsonl là dữ liệu mở rộng giữ provenance và dùng cho CLI. Hai attribution nguồn 2/5 không nhân đôi ID trong tổng. T1 fact_pop, F/R và các ô rho liên quan vẫn NA; 629 chủ thể bot unknown.

Từ gốc D:\MINTQA chạy theo thứ tự: .venv\Scripts\python.exe data/week5/runs/week5_completion_20261212/apply_evidence.py; .venv\Scripts\python.exe data/week5/runs/week5_completion_20261212/summary.py; python data/week5/runs/week5_completion_20261212/render_report.py; .venv\Scripts\python.exe data/week5/runs/week5_completion_20261212/summary.py --check-pdf; .venv\Scripts\python.exe data/week5/runs/week5_completion_20261212/derive_checks.py. Kiểm thử: .venv\Scripts\python.exe -m pytest data/week5/runs/week5_completion_20261212/test_completion.py -q -p no:cacheprovider. CLI cần các universe cũ, scipy trong venv và PyMuPDF trong Python hệ thống. Timestamp thay đổi khi apply lại.

Chưa có resume tăng dần: script chạy lại từ đầu với file tạm và thay thế nguyên tử, không viết vào run cũ. Xem requirements_checklist.json, open_questions.json, condition_coverage.json, condition_change_log.jsonl, date_change_log.jsonl và request_log.json. Chưa tải corpus mới hoặc truy thêm Wikidata history/bot.
