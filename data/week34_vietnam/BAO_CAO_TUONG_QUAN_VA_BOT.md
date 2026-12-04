# Khảo sát tương quan và bài bot — mẫu thực thể gắn Việt Nam

Ngày khảo sát: 03/12/2026. Đây là kết quả thăm dò trên mẫu 1.000 thực thể ứng viên tại [sample_1000.csv](sample_1000.csv), không đại diện ngẫu nhiên cho toàn bộ Wikipedia tiếng Việt hay mọi thực thể Việt Nam.

## Tương quan popularity

Tính Spearman trên từng cặp có đủ hai chỉ số, không thay dữ liệu thiếu bằng 0. Bảng đầy đủ, gồm phân tích theo năm nhóm, ở [correlation_stratified.csv](correlation_stratified.csv). Các kết quả toàn mẫu:

| Hai chỉ số | Số cặp | Spearman ρ |
|---|---:|---:|
| Lượt xem viwiki 2024 và lượt xem enwiki 2024 | 440 | 0,5917 |
| Lượt xem viwiki 2024 và sitelinks hiện tại | 875 | 0,4745 |
| Lượt xem viwiki 2024 và inlinks hiện tại | 875 | 0,2733 |
| Lượt xem enwiki 2024 và sitelinks hiện tại | 463 | 0,6169 |
| Lượt xem enwiki 2024 và inlinks hiện tại | 463 | 0,2733 |
| Sitelinks và inlinks hiện tại | 1.000 | 0,3038 |

Tương quan dương không chứng minh quan hệ nhân quả. Các cặp sử dụng tập thực thể khác nhau do thiếu dữ liệu; lượt xem theo tên hiện tại trong 12 tháng UTC của 2024, trong khi inlinks và sitelinks là số hiện tại. Chưa gộp tên trước khi đổi và redirect, chưa xác nhận tất cả thực thể tồn tại tại T₁.

**Chưa có tương quan với fact_pop** vì phép quét corpus chưa hoàn tất. Sau khi quét xong, script chính sẽ bổ sung các cặp có fact_pop vào popularity_summary.json; cần chạy lại script phân tầng nếu muốn bảng theo nhóm có fact_pop.

## Ước lượng bài do bot tạo

Chọn ngẫu nhiên phân tầng 200/1.000 trang, seed 42: 40 trang trong mỗi nhóm người, địa điểm, tổ chức, tác phẩm và sự kiện. Với mỗi trang, lấy revision sớm nhất hiện thấy, tên người tạo và nhóm bot cục bộ tại thời điểm revision dựa trên nhật ký cấp/gỡ quyền. Dữ liệu chi tiết ở [bot_sample.csv](bot_survey/bot_sample.csv), tóm tắt và mẫu số ở [bot_summary.json](bot_survey/bot_summary.json); phản hồi API và lịch sử quyền được lưu trong bot_survey.

- **5/200 trang (2,5% mẫu)** có người tạo có quyền bot cục bộ tại thời điểm revision sớm nhất: 3 trang nhóm người và 2 trang nhóm địa điểm. Cả năm do cùng một tài khoản, Cheers!-bot, tạo năm 2012. Tài khoản này bị gỡ quyền bot năm 2023, nên chỉ kiểm tra cờ hiện tại sẽ bỏ sót.
- Khi quy trọng số về cơ cấu 1.000 thực thể ban đầu (233 người, 233 địa điểm, 233 tổ chức, 232 tác phẩm, 69 sự kiện), tỷ lệ phát hiện là **2,91%**. Đây là ước lượng điểm theo thiết kế lấy mẫu, không phải tỷ lệ bot đã được xác minh hoàn toàn.
- **45/200 trang** có revision đầu hiển thị tác giả ẩn danh, không thể phân loại theo quyền tài khoản. Phần chưa biết quy trọng số tương đương khoảng **22,52%** mẫu gốc; không gộp nhóm này vào kết luận “không phải bot”.
- Trong năm trang trên, **2 trang** hiện có wikitext dưới ngưỡng thử nghiệm 1.000 byte; tỷ lệ quy trọng số của giao hai điều kiện là **1,17%**. Độ dài hiện tại không phải độ dài khi tạo hoặc tại T₁; dưới 1.000 byte cũng không tự chứng minh là bài sơ khai.

Hạn chế: quyền bot toàn cục, nhật ký bị thiếu/ẩn và lịch sử revision bị xóa hoặc nhập từ nơi khác có thể làm thiếu phân loại. Nhóm không phát hiện quyền bot cục bộ không đồng nghĩa chắc chắn do người viết. Việc suy rộng từ 200 trang có sai số lấy mẫu; vì số bot ít, chưa báo khoảng tin cậy. Ngưỡng bài sơ khai và định nghĩa bot_stub cần được GVHD xác nhận hoặc kiểm tra thủ công trước khi áp dụng.
