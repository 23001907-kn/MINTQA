# MINTQA-VI — bản bàn giao QA tuần 5

Trạng thái PARTIAL. Không coi fact ứng viên hoặc câu hỏi nháp là benchmark đã xác nhận.

Tại thư mục gốc D:\MINTQA, với Python .venv và Python hệ thống có PyMuPDF:

```powershell
$env:PYTHONUTF8='1'
.\.venv\Scripts\python.exe data/week5/submission_qa_20261211/summary.py --pdf data/week5/submission_qa_20261211/bao_cao_tuan5.pdf
.\.venv\Scripts\python.exe -m pytest data/week5/submission_qa_20261211/test_summary.py -q -p no:cacheprovider
.\.venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider
```

CLI đọc candidate facts của bản này và universe đã khóa trong runs; xuất summary.json, summary.csv và pdf_comparison.json. Bảng raw là universe sẵn có, không phải số fact thô đầy đủ của văn bản. Unique dựa trên fact_id, chưa khử trùng ngữ nghĩa; QID chỉ kiểm cú pháp. PDF comparison kiểm từng dòng nguồn–nhãn trên trang 1, không tự xác minh mọi số liệu diễn giải trên các trang còn lại. Wilson và projected yield là null khi không có verdict đã quyết định.

source1_legal_date_audit.json liệt kê 34 văn bản, điều khoản và ID liên quan theo mã nghị quyết trong fact ID; association cần kiểm tra nguồn và điều khoản trước khi dùng làm chứng cứ từng fact. source2_source3_date_audit.json phân biệt ngày nghị quyết và ngày hoạt động. Không tự lấp ngày nguồn 1/3. Năm nhãn bot false là suy luận từ độ dài văn bản T1 sau làm sạch; các trường hợp unknown không bị loại.

Lệnh summary chỉ ghi lại các file tổng hợp trong thư mục này, không sửa candidate, run cũ hoặc PDF. render_report.py dùng Python hệ thống/PyMuPDF; nó ghi lại PDF và ảnh preview trong thư mục này. Sau khi render cần chạy lại lệnh đối chiếu và cập nhật manifest. Các giới hạn research và quyền QID xem docs/week5/open_questions.md.