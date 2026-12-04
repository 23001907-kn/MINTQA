# Phase 06 — Pilot QA tiếng Việt chưa xác minh

## Mục tiêu và phương pháp

Pilot khảo sát cách kết hợp hai quan hệ cho câu hỏi tiếng Việt trong văn học và di sản. Dữ liệu lấy từ `data/drafts/mintqa_vi_pilot_05c.jsonl` (SHA-256 `bda7e2649146503c3b4e61b4c485530a8d81392df39acc5b4a282dfefc0d3e42`), không mở rộng nguồn. Năm mẫu `KEEP_DRAFT` được đưa vào pilot; một mẫu Nguyễn Du–Huế vẫn `REVISE` và chỉ tồn tại trong draft 05C. Phân loại là đánh giá hỗ trợ nghiên cứu, không phải người review phê duyệt. Không mẫu nào là gold benchmark hoặc đã phát hành.

Mỗi fact trong CSV gồm chủ thể, quan hệ, đối tượng, ID và một đoạn evidence cùng URL, nguồn gốc, hash và thời điểm ghi nhận. `chains.jsonl` lưu thứ tự fact, quan hệ và đường đi. `mintqa_vi.jsonl` lưu câu hỏi, đáp án, câu hỏi con, fact/chain/evidence ID và cảnh báo. ID gốc được giữ nguyên; `source05b:`/`source05c:` là ID cục bộ, không phải QID. Literal được giữ nguyên theo nguồn.

Các câu được xây dựng bằng template có kiểm tra ở 04B–05C; xuất lại từ 05C, không dùng LLM hay API. Câu Ngọc Lũ được diễn đạt lại: “Nền văn hóa mà trống đồng Ngọc Lũ thuộc về tồn tại trong khoảng thời gian nào?” Đáp án là khoảng tồn tại của **văn hóa Đông Sơn**, không phải niên đại chiếc trống.

## Kết quả chất lượng

- Tổng: **5 QA, 10 fact, 5 chain**, tất cả 2 hop; lĩnh vực {'văn học': 4, 'văn hóa và di sản': 1}.
- 5/5 QA giữ `KEEP_DRAFT`, `DRAFT_UNVERIFIED`, `gold_eligible=false`, `released=false`; không có REVISE/REJECT trong file QA. Tất cả evidence là ứng viên chưa được người thật xác minh.
- **10 fact có đoạn và URL nguồn**, hash bản lưu văn bản hợp lệ; 0 nguồn được khẳng định đã được reviewer xác minh. Các đoạn của mỗi QA có thể nằm trong cùng trang hoặc nguồn khác; chưa có mẫu nào chứng minh cần truy xuất nhiều tài liệu.
- Không có câu hỏi trùng chính xác trong 5 mẫu; nhiều mẫu cùng cấu trúc tác phẩm–tác giả nên vẫn có sự tương đồng. Cả 5 có nguy cơ shortcut hoặc nguồn đơn lẻ chứa cả hai quan hệ; tính duy nhất chưa chứng minh trên tập nguồn đầy đủ.
- Không tìm thấy mâu thuẫn trực tiếp trong các đoạn đã kiểm tra; không chứng minh không có mâu thuẫn bên ngoài. Địa danh huyện Điện Bàn theo cách nguồn mô tả, không suy ra địa giới hiện tại. Quy chiếu tác phẩm/nhân vật và đơn vị thời gian cần review.

| # | Câu hỏi | Đáp án ứng viên | Nguồn theo hop |
|---|---|---|---|
| 1 | Tên khai sinh của tác giả Dế Mèn phiêu lưu ký là gì? | Nguyễn Sen | [Hop 1](https://baotangvanhoc.vn/cau-chuyen-nha-van/chu-tich-nuoc-tham-nha-van-to-hoai-nam-vien/) · [Hop 2](https://baotangvanhoc.vn/cau-chuyen-nha-van/chu-tich-nuoc-tham-nha-van-to-hoai-nam-vien/) |
| 2 | Tác giả truyện ngắn Vợ nhặt qua đời tại đâu? | Hà Nội | [Hop 1](https://baotangvanhoc.vn/giai-thuong-nha-nuoc/dot-1-giai-thuong-nha-nuoc/nha-van-kim-lan-1921-2007/) · [Hop 2](https://baotangvanhoc.vn/giai-thuong-nha-nuoc/dot-1-giai-thuong-nha-nuoc/nha-van-kim-lan-1921-2007/) |
| 3 | Tác giả Bài thơ chim Chơ Rao sinh tại huyện nào? | huyện Điện Bàn | [Hop 1](https://baotangvanhoc.vn/cau-chuyen-nha-van/nha-tho-thu-bon-hanh-trinh-mang-noi-dau-da-cam/) · [Hop 2](https://baotangvanhoc.vn/cau-chuyen-nha-van/nha-tho-thu-bon-hanh-trinh-mang-noi-dau-da-cam/) |
| 4 | Tác giả bài thơ Đồng chí được trao Giải thưởng Hồ Chí Minh về Văn học Nghệ thuật vào năm nào? | năm 2000 | [Hop 1](https://baotangvanhoc.vn/giai-thuong-ho-chi-minh/dot-2/nha-tho-chinh-huu-1926-2007-2/) · [Hop 2](https://baotangvanhoc.vn/giai-thuong-ho-chi-minh/dot-2/nha-tho-chinh-huu-1926-2007-2/) |
| 5 | Nền văn hóa mà trống đồng Ngọc Lũ thuộc về tồn tại trong khoảng thời gian nào? | thế kỷ VII trước Công nguyên đến thế kỷ I–II sau Công nguyên | [Hop 1](https://baotanglichsu.vn/VI/Articles/1001/19707/bao-vat-quoc-gia-viet-nam-trong-djong-ngoc-lu.html) · [Hop 2](https://baotanglichsu.vn/vi/Articles/3101/16655/van-hoa-djong-son-o-viet-nam-90-nam-phat-hien-va-nghien-cuu-phan-1.html) |

## Nguồn và giới hạn

Các URL và vị trí đoạn nằm tại từng fact/evidence. Snapshot ở `data/raw/phase05c_rendered/` là văn bản công cụ web hiển thị, có thể rút gọn hoặc cache; hash là hash của bản hiển thị, không phải HTML gốc. Thời điểm là lúc ghi nhận văn bản, không phải ngày xuất bản hay lúc tải từ máy chủ nguồn. Các fact vẫn cần review; ba câu cùng dùng quan hệ tác phẩm–tác giả, một số nguồn có cùng cơ quan. 5 mẫu là pilot nội bộ, chưa phù hợp làm benchmark gold. Trước khi mở rộng cần lưu nguồn gốc khi được phép, kiểm tra nguồn độc lập, tính duy nhất, shortcut và xác nhận con người.

## Kiểm thử

` .\.venv\Scripts\python.exe -m pytest -q `: 57 passed in 1.85s. Đã kiểm tra đọc CSV/JSONL UTF-8, khóa ngoại, trạng thái chưa gold và tái lập byte của các file đầu ra từ cùng đầu vào và tham số.
