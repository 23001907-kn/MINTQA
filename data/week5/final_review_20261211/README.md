# MINTQA-VI — final review tuần 5

Trạng thái PARTIAL. Các file trong thư mục này là bản mới; universe và bản submission cũ vẫn được giữ nguyên.

Từ D:\MINTQA, dùng .venv có scipy/pytest và Python hệ thống có PyMuPDF:

```powershell
$env:PYTHONUTF8='1'
.\.venv\Scripts\python.exe data/week5/final_review_20261211/summary.py
python data/week5/final_review_20261211/render_report.py
.\.venv\Scripts\python.exe data/week5/final_review_20261211/summary.py --check-pdf
.\.venv\Scripts\python.exe -m pytest data/week5/final_review_20261211/test_review.py -q -p no:cacheprovider
.\.venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider
```

summary.py đọc candidate, popularity, universe gốc và các file evidence liên quan; dùng hàm tính nguồn trong submission_qa_20261211/summary.py. Nó xuất summary.json, summary.csv và report_lines.json. render_report.py vẽ PDF từ report_lines.json; --check-pdf so sánh tất cả dòng chuẩn với bốn trang trích từ PDF. Đây là phép đối chiếu nội dung/số liệu, không tự xác minh tính đúng của nguồn, định danh hoặc ngữ nghĩa.

Candidate giữ nguyên ID. date_change_log.json liệt kê 52 ngày quan hệ nguồn 2 chuyển về null do ngày hiệu lực văn bản không đủ để chứng minh ngày quan hệ. Ngày pháp lý vẫn ở effective_date_basis. source1_relation_date_groups.json nhóm fact theo mã nghị quyết và quan hệ; URL có mã tương ứng chỉ là chỉ dấu, chưa chứng minh nội dung từng fact. sample_reviews.jsonl lưu 77 lượt theo nguồn, C1–C5, evidence, điều kiện thiếu và bước tiếp theo; các verdict giữ nguyên.

Raw là universe đã lưu, không chứng minh đã thu đủ nguồn. Unique theo fact ID, chưa phải khử trùng ngữ nghĩa; QID hai đầu chưa xác nhận identity. Benchmark chưa thể đo, bot unknown không phải false, fact_pop T1/F-R là NA. Kết quả 2026 chỉ là đồng xuất hiện với alias hiện tại. Xem docs/week5/open_questions.md.

Các lệnh summary/render ghi lại đầu ra dẫn xuất trong thư mục này; không sửa candidate, popularity, dữ liệu nguồn hay bản cũ. Muốn so sánh checksum sau khi tái lập cần cập nhật manifest vì PDF có thể chứa metadata thay đổi.