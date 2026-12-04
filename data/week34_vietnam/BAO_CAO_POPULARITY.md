# Chỉ số popularity của mẫu thực thể gắn với Việt Nam

Thời điểm thu thập: 03/12/2026; T₁ đã chọn: hết ngày 31/12/2024 theo giờ Việt Nam. Dữ liệu ở [popularity_1000.csv](popularity_1000.csv), thống kê và tương quan ở [popularity_summary.json](popularity_summary.json). Dữ liệu này không dùng kết quả từ mẫu ngẫu nhiên cũ.

| Chỉ số | Có kết quả | Diễn giải |
|---|---:|---|
| `vi_views_2024` | 875/1.000 | Tổng 12 tháng lượt xem bài viwiki theo tên hiện tại; còn thiếu tháng hoặc lỗi thì để trống. |
| `vi_inlinks_current` | 1.000/1.000 | Số trang namespace 0 không là redirect trỏ trực tiếp tới trang, tại lúc truy vấn. |
| `global_sitelinks_current` | 1.000/1.000 | Số sitelinks Wikidata hiện tại, bao gồm cả các dự án Wikimedia, không chỉ Wikipedia. |
| `en_views_2024` | 463/1.000 | Tổng 12 tháng lượt xem enwiki theo tên hiện tại. Có 500 thực thể không có sitelink enwiki tại thời điểm truy vấn; còn lại thiếu tháng hoặc lỗi. |
| `fact_pop` | Chưa có kết quả cuối | Có 1.000 cặp fact ứng viên trong [fact_pairs_candidate.csv](fact_pairs_candidate.csv); đã tải dump, phép quét chưa hoàn tất. Ô trống không có nghĩa là 0. |

875 + 125 chỉ phân biệt đủ và không đủ tháng, không thể suy toàn bộ tháng thiếu có 0 lượt xem. Pageviews dùng khoảng tháng UTC 01–12/2024 và tên trang hiện tại; chưa gộp tên cũ, redirect, hay xác minh tên và thực thể tại T₁. Không suy từ sitelink hiện tại rằng liên kết đó đã tồn tại tại T₁. Số inlinks và sitelinks hiện tại không phải snapshot lịch sử. Các kết quả dựa trên API có thể thay đổi theo thời gian.

## Tương quan Spearman thăm dò

| Cặp chỉ số | Số cặp đủ dữ liệu | ρ |
|---|---:|---:|
| Lượt xem vi – lượt xem en | 440 | 0,5917 |
| Lượt xem vi – sitelinks hiện tại | 875 | 0,4745 |
| Lượt xem vi – inlinks hiện tại | 875 | 0,2733 |
| Lượt xem en – sitelinks hiện tại | 463 | 0,6169 |
| Lượt xem en – inlinks hiện tại | 463 | 0,2733 |
| Sitelinks – inlinks hiện tại | 1.000 | 0,3038 |

Mẫu được lấy theo điều kiện Wikidata hiện tại và giới hạn truy vấn, không đại diện ngẫu nhiên toàn bộ tri thức Việt Nam. Chưa lọc các trang được tạo sau T₁, chưa chia loại hoặc kiểm định độ nhạy; các hệ số không chứng minh nguyên nhân. Để trống dữ liệu thiếu, không thay bằng 0.

## Fact ứng viên và phạm vi

Mỗi thực thể được chọn tối đa một fact có object cũng nằm trong mẫu, từ statement Wikidata hiện tại. Đã chọn 1.000 fact; P17 chiếm 395, P27 chiếm 222, P495 chiếm 199. Đây là một lựa chọn kỹ thuật và bị lệch mạnh về quan hệ với Việt Nam, không phải mẫu fact đại diện hay được người thật xác nhận. Chưa chứng minh giá trị tại T₁.

Script [week34_vietnam_fact_pop.py](../../scripts/week34_vietnam_fact_pop.py) đếm trên dump viwiki 01/11/2026 đã tải. Để có kết quả cần hoàn tất chạy script và kiểm tra checksum, độ phủ alias, xử lý tiếng Việt, ranh giới câu và các tên trùng. Đếm đồng xuất hiện chỉ là xấp xỉ, không xác nhận ý nghĩa quan hệ. Phép quét đã được dừng sau khi đo 10.000 trang trong 243 giây; chưa có số đếm toàn corpus. Có thể chạy lại bằng lệnh: .venv/Scripts/python.exe scripts/week34_vietnam_fact_pop.py. Script hiện chưa có cơ chế tiếp tục từ checkpoint.


## Cập nhật: bổ sung ô thiếu và tính fact_pop

Ngày 03/12/2026, bảng popularity_1000.csv được bổ sung tổng lượt xem quan sát được và lý do thiếu cho từng ngôn ngữ. Với tiếng Việt: 37 trường hợp có một phần số tháng, 88 phản hồi 404; với tiếng Anh: 11 có một phần số tháng, 26 phản hồi 404 và 500 không có sitelink enwiki hiện tại. Tổng quan sát không khẳng định là tổng 12 tháng. Theo tài liệu Wikimedia, 404 hoặc tháng bị bỏ trống có thể là 0 hoặc dữ liệu chưa được nạp; không có căn cứ để thay toàn bộ bằng 0: https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/documentation/troubleshooting.html.

Đã chạy lại phép quét fact_pop theo checkpoint. Trạng thái nằm trong fact_pop_run_status.json, tiến độ số trang trong fact_pop_checkpoint.json. Khi quét kết thúc thành công, script tự tạo fact_pop_20261101.csv, ghép vào popularity_1000.csv và cập nhật popularity_summary.json. Bộ lọc sơ bộ theo từng đoạn wikitext và tách câu theo quy tắc đơn giản có thể bỏ sót trường hợp markup hoặc biên câu phức tạp; alias trùng tên có thể gây đếm nhầm. Cần kiểm tra thủ công trước khi coi số đo là nhãn chuẩn.
