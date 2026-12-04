# Mẫu khảo sát thực thể gắn với Việt Nam

Mẫu gồm 1.000 **ứng viên** có bài Wikipedia tiếng Việt, được tuyển theo các quan hệ Wikidata gắn với Việt Nam (Q881). File [sample_1000.csv](sample_1000.csv) giữ tên, QID, nhóm, URL và tiêu chí tự động.

| Nhóm | Điều kiện sơ bộ | Số |
|---|---|---:|
| Người | P31 = người, P27 = quốc tịch Việt Nam | 233 |
| Địa điểm | P17 = Việt Nam, thuộc một trong các loại địa điểm đã cấu hình | 233 |
| Tổ chức | P17 = Việt Nam, thuộc một trong các loại tổ chức đã cấu hình | 233 |
| Tác phẩm | P495 = quốc gia xuất xứ Việt Nam, thuộc một trong các loại tác phẩm đã cấu hình | 232 |
| Sự kiện | P17 = Việt Nam, thuộc một trong các loại sự kiện đã cấu hình | 69 |

Mẫu lấy từ các tập ứng viên đầu tiên do truy vấn Wikidata trả về (tối đa 600 mỗi nhóm); sau đó sắp xếp QID và xáo trộn với seed 42, loại trùng QID. Kết quả truy vấn lưu trong các file JSON trong thư mục này; script và danh sách loại chi tiết ở `scripts/week34_vietnam_discover.py` và `scripts/week34_vietnam_sample.py`. Việc xáo trộn tái lập trên tập ứng viên đã lưu, nhưng truy vấn có LIMIT không đảm bảo ngẫu nhiên hay đại diện toàn bộ Wikidata. Bốn nhóm được bù số lượng vì chỉ tìm được 69 ứng viên sự kiện theo bộ lọc hiện dùng.

Quan hệ Wikidata và tên bài chưa được con người xác minh từng dòng; quốc tịch và quốc gia/xuất xứ hiện tại không chứng minh sự tồn tại hoặc giá trị tại T₁. Một số mục loại rộng như nhà ga và bài hát có thể tập trung theo cấu trúc Wikidata. Mẫu chưa kiểm tra revision trước T₁, lịch sử tên, bot hay các chỉ số popularity. Các mẫu và số liệu thăm dò cũ trong `data/week34/` không phải kết quả đo trên mẫu này. Tiếp theo cần kiểm tra từng điều kiện tại T₁, tính các chỉ số và rà soát chất lượng mẫu trước khi rút kết luận.
