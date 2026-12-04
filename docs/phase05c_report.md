# Phase 05C — Tuyển chọn và mở rộng QA pilot

## Kết quả

Pilot có **6 QA: 5 KEEP_DRAFT, 1 REVISE, 0 REJECT** trong các bản ghi xuất. Giữ 3 KEEP và 1 REVISE từ 05B; bổ sung **4 fact và 2 chain ứng viên mới**, không tính hai chain là gold. Không đưa sáu mẫu REJECT của 05A vào pilot. Tất cả bản ghi `DRAFT_UNVERIFIED`, `gold_eligible=false`, `released=false`.

Đã kiểm tra 3 trang mới và mở lại 3 trang nguồn 05B: tổng **6 trang nguồn** trong đợt này, dưới giới hạn 15 trang mới. Không tạo thêm câu trùng mẫu để đạt mục tiêu 8–12.

Các mẫu là chuỗi hai quan hệ có intermediate answer; **0/6 mẫu đã chứng minh đòi hỏi truy xuất nhiều tài liệu**. Cả 6 có nguy cơ shortcut: 5 mẫu có một tài liệu chứa cả hai quan hệ; với Nguyễn Du, trang Bộ được 05A kiểm tra cũng nêu cả tác giả và nơi mất. Chưa xác minh độc lập rằng mọi người cần hai bước và chưa chứng minh tính duy nhất.

## Bảng đánh giá từng câu

| Câu hỏi → đáp án | Hai bước và nguồn từng hop | Chất lượng / vấn đề |
|---|---|---|
| Tên khai sinh của tác giả Dế Mèn phiêu lưu ký là gì? → Nguyễn Sen | Dế Mèn phiêu lưu ký → Tô Hoài → Nguyễn Sen; [cùng bài Bảo tàng Văn học](https://baotangvanhoc.vn/cau-chuyen-nha-van/chu-tich-nuoc-tham-nha-van-to-hoai-nam-vien/), dòng L29 và L32/L36 của bản văn bản lưu. | KEEP_DRAFT. Các đoạn được chọn tách biệt nhưng một bài có cả hai thông tin; chưa xác minh định danh hay nguồn độc lập. |
| Tác giả truyện ngắn Vợ nhặt qua đời tại đâu? → Hà Nội | Vợ nhặt → Kim Lân → Hà Nội; [tiểu sử Kim Lân](https://baotangvanhoc.vn/giai-thuong-nha-nuoc/dot-1-giai-thuong-nha-nuoc/nha-van-kim-lan-1921-2007/), mục tác phẩm và tiểu sử. | KEEP_DRAFT. Cùng bài, tác giả được suy từ danh mục tác phẩm; cần xác nhận tác phẩm, người và nơi mất. |
| Tác giả Bài thơ chim Chơ Rao sinh tại huyện nào? → huyện Điện Bàn | Bài thơ chim Chơ Rao → Thu Bồn → huyện Điện Bàn; [bài về Thu Bồn](https://baotangvanhoc.vn/cau-chuyen-nha-van/nha-tho-thu-bon-hanh-trinh-mang-noi-dau-da-cam/), L33–L34. | KEEP_DRAFT. Hai đoạn liền nhau trong một bài; giữ “huyện” theo nguồn, không khẳng định địa giới hiện nay. |
| Tác giả Truyện Kiều qua đời ở đâu? → Huế | Truyện Kiều → Nguyễn Du → Huế; [Wikipedia Truyện Kiều](https://vi.wikipedia.org/wiki/Truy%E1%BB%87n_Ki%E1%BB%81u?oldid=75668390), [Wikipedia Nguyễn Du](https://vi.wikipedia.org/wiki/Nguy%E1%BB%85n_Du?oldid=75588684), [Bộ Văn hóa](https://bvhttdl.gov.vn/thong-cao-bao-chi-ky-niem-250-nam-ngay-sinh-dai-thi-hao-nguyen-du-danh-nhan-van-hoa-the-gioi-17652015-7219.htm). | REVISE. Giữ nguyên 05A/05B: cần phân xử địa danh và nguồn, trang Bộ có cả hai fact và các ngày mất khác nhau. |
| Tác giả bài thơ Đồng chí được trao Giải thưởng Hồ Chí Minh về Văn học Nghệ thuật vào năm nào? → năm 2000 | Đồng chí → Chính Hữu → năm 2000; [tiểu sử Chính Hữu](https://baotangvanhoc.vn/giai-thuong-ho-chi-minh/dot-2/nha-tho-chinh-huu-1926-2007-2/), L45 và L47–L48. | KEEP_DRAFT. L45 dùng đại từ quy chiếu Chính Hữu theo tiểu sử; giải thưởng được hỏi đích danh. Hai fact cùng trang; cần review quy chiếu. |
| Nền văn hóa của trống đồng Ngọc Lũ tồn tại trong khoảng thời gian nào? → thế kỷ VII trước Công nguyên đến thế kỷ I–II sau Công nguyên | Trống Ngọc Lũ → văn hóa Đông Sơn → khoảng thời gian; [trang hiện vật](https://baotanglichsu.vn/VI/Articles/1001/19707/bao-vat-quoc-gia-viet-nam-trong-djong-ngoc-lu.html) L15–L16; [trang nghiên cứu Đông Sơn](https://baotanglichsu.vn/vi/Articles/3101/16655/van-hoa-djong-son-o-viet-nam-90-nam-phat-hien-va-nghien-cuu-phan-1.html) L16. | KEEP_DRAFT. Câu hỏi hỏi niên đại **nền văn hóa**, không phải niên đại riêng của trống. Trang thứ hai cũng nêu Ngọc Lũ trong mục Đông Sơn, nên không chứng minh bắt buộc truy xuất hai trang. Mốc và định danh còn cần review chuyên môn. |

Các evidence ID và fact ID cùng câu hỏi con, đáp án từng hop được giữ trong JSONL. `quality_status` là đánh giá hỗ trợ của trợ lý, không phải quyết định reviewer. Không ghi nhận mâu thuẫn trực tiếp trong các đoạn dùng cho 5 KEEP, nhưng việc này không chứng minh không có mâu thuẫn trong nguồn khác. Đáp án có thể thiếu duy nhất vì tập nguồn chưa đầy đủ.

## Bản lưu nguồn và UTF-8

[Manifest](../data/raw/phase05c_rendered/manifest.json) ghi URL, thời điểm ghi nhận UTC và SHA-256 từng file `source_01.txt` đến `source_06.txt`. Đây là **bản văn bản hiển thị do công cụ web trả về**, gồm số dòng và có thể là nội dung đã được công cụ cache hoặc rút gọn; hash xác nhận bytes của bản đó, **không phải hash HTML gốc** và thời điểm là thời điểm ghi nhận bản hiển thị, không phải thời điểm máy chủ gốc phát hành. Truy cập mạng trực tiếp từ môi trường lệnh không kết nối được, nên không tuyên bố đã tải HTML gốc. Bản lưu cũ không bị sửa.

Đã kiểm tra UTF-8, QADraft, fact ID và SHA-256 của các bản lưu; mỗi đoạn bằng chứng mới đều xuất hiện trong bản lưu tương ứng. Với mẫu Nguyễn Du giữ evidence và nguồn 05A/05B hiện có; không thêm hash giả. Chuỗi được kiểm tra về quan hệ không tương đương đã kiểm chứng sự thật hoặc đủ điều kiện phát hành.

## Kiểm thử

`.\.venv\Scripts\python.exe -m pytest -q` → **57 passed in 3.09s**. Kiểm tra ngoại tuyến riêng: cả 6 bản ghi QADraft hợp lệ, evidence ID khớp fact và các đoạn có snapshot khớp bytes/hash. Không sửa mã, schema, lịch sử review, hoặc tạo gold.