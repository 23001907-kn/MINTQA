# MINTQA-VI — ba việc tuần 5

Trạng thái ba việc và bàn giao: PARTIAL. Không coi universe ứng viên là kiểm kê nguồn đầy đủ hoặc là benchmark đã được xác nhận.

Từ D:\MINTQA, với Python .venv có scipy/pytest và Python hệ thống có PyMuPDF:

```powershell
$env:PYTHONUTF8='1'
.\.venv\Scripts\python.exe data/week5/final_three_tasks_20261211/summary.py
.\.venv\Scripts\python.exe data/week5/final_three_tasks_20261211/sample_statistics.py
python data/week5/final_three_tasks_20261211/render_report.py
.\.venv\Scripts\python.exe data/week5/final_three_tasks_20261211/summary.py --check-pdf
.\.venv\Scripts\python.exe -m pytest data/week5/final_three_tasks_20261211/test_three_tasks.py -q -p no:cacheprovider
.\.venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider
```

Script summary đọc candidate, popularity và universe đã khóa, xuất bảng nguồn × nhãn, summary.json/CSV và report_lines.json. Wilson/tỷ lệ đạt/yield để NA khi còn UNVERIFIED trong nhóm; nguồn 6 có n=N=1 nên chỉ kết luận trong universe một fact. PDF được render từ report_lines.json; đối chiếu 90 dòng kiểm nội dung PDF, không tự xác minh tính hợp lệ của mọi nguồn.

sample_audit.json kiểm lại seed và IDs; sample_reviews.jsonl giữ C1–C5 và nguồn. S6-B-VLEAGUE1-202425-CHAMPION PASS sau kiểm VPF và revision T1; ngày 15/06 là ngày chắc chắn vô địch sớm ở vòng 25, không phải ngày nhận cúp. fact_change_log.json ghi thay đổi. f1_t1_semantic_review.json chỉ ra revision T1 chứa ngày cuối tuần đua, cần phân biệt lịch dự kiến và ngày đua thực tế, chưa đổi verdict.

source_coverage.json ghi phạm vi và giới hạn từng nguồn. missing_facts.jsonl không xem object literal là QID giả; dedup_audit.json không suy dedup ngữ nghĩa từ tên. 16 cặp nhân sự từ priority pivot là hồ sơ quan sát đang review, chưa đưa vào universe fact hay tính là VI-UPD chính thức.

popularity_results.jsonl giữ 1.000 fact, không quét lại dump 2026. Các trang false theo độ dài T1/creator có provenance trong bot_targeted_responses.json hoặc bot_creator_probe.json và nguồn cũ; 629 subject unknown, không được xem là false. Snapshot gần T1 chưa xác minh được; mirror_probes.json và network_probes.json lưu phạm vi tìm kiếm. F/R và fact_pop lịch sử để null.

Các lệnh summary, sample_statistics và render chỉ ghi file dẫn xuất trong thư mục này. Không chạy prepare.py, apply_bot.py hoặc validate_vpf.py như bước tái lập thông thường vì chúng là thao tác xây dựng một lần. Không sửa run cũ; nếu tái render, hash PDF có thể đổi và cần cập nhật manifest. Các yêu cầu VI-POP/TI/UPD chưa đo được; xem benchmark_gaps.json và docs/week5/open_questions.md.