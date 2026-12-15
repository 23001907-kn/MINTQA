# MINTQA-VI — tái lập bàn giao tuần 5

Trạng thái nghiên cứu: **PARTIAL**. Các file là bản bàn giao trung thực với các khoảng trống, không phải bộ benchmark đã được xác nhận. Đọc `docs/week5/open_questions.md` và `benchmark_gaps.json` trước khi sử dụng.

## Môi trường và lệnh

Chạy tại `D:\MINTQA` trên Windows, Python của `.venv`, bật UTF-8. Dependencies chính dùng ở đây: `scipy`, `pytest`, `requests`, `psutil`; pipeline 11H cần các phụ thuộc của repository. Máy này dùng Python hệ thống có PyMuPDF 1.27.2.3 và font Windows Arial/Consolas để render PDF, không cài thêm thư viện vào `.venv`.

```powershell
$env:PYTHONUTF8='1'
.\.venv\Scripts\python.exe data/week5/final_delivery/inspect_question_bank.py
.\.venv\Scripts\python.exe data/week5/final_delivery/build_delivery.py
.\.venv\Scripts\python.exe data/week5/final_delivery/build_delivery.py --summarize
.\.venv\Scripts\python.exe data/week5/final_delivery/benchmark_check.py
python data/week5/final_delivery/render_report.py
.\.venv\Scripts\python.exe -m pytest data/week5/final_delivery/test_delivery.py -q -p no:cacheprovider
.\.venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider
```

Các lệnh build ghi lại file dẫn xuất trong `final_delivery`; không chạy vào file nguồn. `--summarize` đọc candidate và universe gốc của nguồn 1 làm audit phụ, in bảng source × label; source 1 raw là universe trước 9 cặp trùng, không phải tổng fact trích từ mọi văn bản. Các nguồn khác raw là universe có sẵn, không chứng minh thu thập đầy đủ. Số sự kiện NA khi thiếu định danh sự kiện nhất quán.

Để tái thu thập, `probe_sources.py` / `probe_archive.py` và `collect_bot_evidence.py` gọi mạng và ghi cache trong thư mục này. API đã trả invalidparammix cho truy vấn revision nhiều page, sau đó HTTP 429; **không chạy lại nguyên script bot đó** cho đến khi sửa thành truy vấn một page và giới hạn tốc độ. Không biến 429 thành kết quả âm tính. Không cần chạy lại mạng để tái lập các số hiện có.

## Bốn sản phẩm

1. `bao_cao_tuan5.pdf` (4 trang) và nguồn `report_source.txt`/`render_report.py`.
2. `candidate_facts.jsonl`: mỗi dòng một ID fact, 20 trường yêu cầu cùng `source_ids`, `provenance`, `checks_by_source`, `original_fact`. Hai ID xuất hiện ở cả nguồn 2 và 5 chỉ có một dòng. Các nhãn đang là provisional; không gộp thêm bằng tên. `label_summary.json` là bảng nguồn × nhãn; `source_summary.json` là tổng theo nguồn. Trùng ngữ nghĩa xuyên nguồn chưa hoàn chỉnh.
3. `build_delivery.py --summarize`: tính từ chính candidate, cùng universe nguồn 1 dùng xác định số trước khử trùng. Các mục Wilson và projected_yield bằng null khi n_decided=0.
4. `popularity_results.jsonl`: 1.000 fact mẫu seed 20261204. Mỗi dòng có property, provenance, hai count 2026 theo policy, missing_reasons và các chỉ số/nhãn chưa có để null hoặc unknown. Alias hiện tại không chứng minh tồn tại tại ngày dump; revision T1 Wikidata, nếu có, ghi revision ID và timestamp.

Các ma trận trước/sau nằm ở `spearman_before.json`, `spearman_after_excluding_confirmed_bot.json`; sau loại chỉ là phép toán giữ toàn bộ unknown và không xác định tác động bot. `spearman_delta.json` để null. `bot_stub_summary.json` đếm chủ thể duy nhất theo loại. Pageviews là số tháng theo tên trang cụ thể; cần rà đổi tên/redirect. Lượt quan sát theo fact có thể lặp chủ thể. Inlinks được ghi ngày đo 03/12/2026, không phải T1.

## Nguồn và giới hạn

- T1 2024-12-31 16:59:59 UTC; T2 2025-12-31 16:59:59 UTC. Dump 2026 của `data/week34_vietnam/viwiki-20261101-pages-articles.xml.bz2`, SHA-256 `5df7ad2f3d57c30f7990bebeb573d94722a181e87d7f373083bd85c8e7c82c9f`.
- Sample `runs/prompt11a_20261209/sample.jsonl`, SHA-256 `b655a3ad9c5284c4d8e5196476acf5be7f70ac3e1946613175fcc3d5ba3c1521`; 200/1.000 P17/P27/P495.
- Snapshot 12/2024 và 01/2025 chưa tìm được: hai URL dumps trả 404; các truy vấn Archive.org được ghi cụ thể, không chứng minh không có bản khác. History có 46 phần, 26.200.633.632 byte nén, dung lượng trống đo 24.557.768.704 byte; streaming từng phần cần chứng minh coverage, chưa chạy.
- Nguồn 6–7: 08A đo 93 giây tường, 09A đo 83,34 giây tường cho ba phiên API; không phải thời gian lao động thuần. Chưa biết toàn bộ thời gian trước đó hoặc quy đổi giờ/ngày, nên chưa biết phần còn lại của ngân sách hai ngày.
- `manifest.json` ghi đường dẫn và SHA-256 các input/output thực sự dùng, GATE, lệnh và kiểm thử. File bot thu thập không chứa nhãn khẳng định khi chưa xác minh được hai điều kiện.
Phiên kiểm tra: Python `.venv` 3.13.7; scipy 1.18.1, pytest 9.2.0, requests 2.34.2, psutil 7.2.2. Mã nguồn bộ đếm 11H không thay đổi; các file `fact_results.json` của 11H giữ giá trị null theo pipeline cũ, file đã hậu xử lý ở 11H và `popularity_results.jsonl` chứa kết quả lexical hoàn chỉnh với caveat.
