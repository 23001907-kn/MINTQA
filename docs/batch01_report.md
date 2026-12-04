# Batch 01 — Mở rộng QA candidate

## Phạm vi và số lượng

Đã đọc năm QA pilot, báo cáo Phase 07 và kết quả Phase 08. File `data/drafts/mintqa_vi_batch01.jsonl` gồm **6 candidate**, chưa đạt mục tiêu thăm dò 30–50:

- **3 KEEP_DRAFT**, **3 REVISE**, **0 REJECT** trong file. Hai KEEP là mẫu Phase 07 có khuyến nghị KEEP_CANDIDATE; một KEEP mới. Hai REVISE mới và mẫu Sang thu từ Phase 08 vẫn giữ REVISE. Ba mẫu pilot được Phase 07 khuyến nghị REVISE không được đưa lại thành mẫu đạt.
- **6 chuỗi 2 hop**, 0 chuỗi 3 hop. Cả sáu là `STRUCTURAL_MULTI_HOP` theo quan hệ; không có mẫu nào được khẳng định multi-document trong Batch 01.
- Truy xuất: **5 SINGLE_DOCUMENT_SUFFICIENT**, **1 UNDETERMINED**, **0 MULTI_DOCUMENT_SUPPORTED**. Năm câu có shortcut ở cấp tài liệu: một trang nguồn chứa cả hai fact. Với Sang thu chưa xác định vì corpus A/B chưa lưu đầy đủ; nhãn multi-document của Phase 08 chỉ là đánh giá thăm dò và không được coi là xác nhận trong bản batch.
- Lĩnh vực: 3 văn học, 1 văn hóa–âm nhạc, 1 lịch sử–di sản, 1 khoa học–thiên nhiên. Sáu mẫu có sáu chuỗi quan hệ khác nhau, nhưng bốn chuỗi vẫn khởi đầu bằng tác phẩm → tác giả.

| Chuỗi quan hệ | Số QA |
|---|---:|
| P50 → SOURCE_BIRTH_NAME | 1 |
| P50 → SOURCE_HO_CHI_MINH_PRIZE_YEAR | 1 |
| P50 → SOURCE_BIRTH_YEAR | 1 |
| P50 → SOURCE_BIRTH_CITY | 1 |
| SOURCE_INSCRIBED_ERA → SOURCE_ERA_RULER | 1 |
| SOURCE_DISCOVERED_SPECIES → SOURCE_SCIENTIFIC_NAME | 1 |

Các `SOURCE_*` là nhãn quan hệ cục bộ, không phải mã property Wikidata. Fact ID và chain ID cũ được giữ; ID `batch01:*` mới là ID nội bộ, không khẳng định QID.

## Sáu ví dụ thực tế

1. **Tên khai sinh của tác giả Dế Mèn phiêu lưu ký là gì?** → Nguyễn Sen. Tác phẩm → Tô Hoài → tên khai sinh. [Nguồn](https://baotangvanhoc.vn/cau-chuyen-nha-van/chu-tich-nuoc-tham-nha-van-to-hoai-nam-vien/). `KEEP_DRAFT`; một trang cung cấp hai fact, chưa xác minh tính duy nhất.
2. **Tác giả bài thơ Đồng chí được trao Giải thưởng Hồ Chí Minh về Văn học Nghệ thuật vào năm nào?** → năm 2000. Đồng chí → Chính Hữu → năm giải. [Nguồn](https://baotangvanhoc.vn/giai-thuong-ho-chi-minh/dot-2/nha-tho-chinh-huu-1926-2007-2/). `KEEP_DRAFT`; cần đọc ngữ cảnh để xác định tác giả, có shortcut cùng trang.
3. **Tác giả bài thơ Sang thu sinh năm nào?** → 1942. Sang thu → Hữu Thỉnh → năm sinh. [Nguồn tác giả](https://ct.qdnd.vn/van-hoc-nghe-thuat/tro-chuyen-voi-sang-thu-523992), [nguồn năm sinh](https://baotangvanhoc.vn/giai-thuong-nha-nuoc/dot-1-giai-thuong-nha-nuoc/nha-tho-huu-thinh-2/). `REVISE`; bản lưu corpus chưa đầy đủ, chưa thể tái lập hoặc khẳng định không có shortcut.
4. **Tác giả Tiến quân ca sinh tại thành phố nào?** → Hải Phòng. Tiến quân ca → Văn Cao → nơi sinh. [Tiểu sử Văn Cao](https://baotangvanhoc.vn/giai-thuong-ho-chi-minh/dot-1/nha-tho-hoa-sy-nhac-sy-van-cao-1923-1995/). `KEEP_DRAFT`; hai fact cùng trang, cần đọc ngữ cảnh tiểu sử và xác nhận định danh.
5. **Niên hiệu khắc trên Môn hạ sảnh ấn thuộc đời vua nào?** → Trần Duệ Tông. Ấn → niên hiệu Long Khánh → đời vua theo [nguồn Bảo tàng Lịch sử](https://baotanglichsu.vn/VI/Articles/1001/13636/gioi-thieu-bao-vat-quoc-gia-6-mon-ha-sanh-an-an-cua-sanh-mon-ha.html). `REVISE`; hai thông tin cùng đoạn, có shortcut và cần nhà nghiên cứu xác minh bối cảnh niên hiệu/niên đại.
6. **Theo bài viết của VnExpress, loài thú được phát hiện tại Vườn quốc gia Vũ Quang vào tháng 5 năm 1992 có tên khoa học gì?** → Pseudoryx nghetinhensis. Mô tả phát hiện → sao la → tên khoa học theo [bài viết](https://vnexpress.net/gan-30-nam-tim-kiem-sao-la-4107281.html). `REVISE`; sự kiện có thể không xác định duy nhất loài và hai fact ở cùng tài liệu; chưa xác minh phân loại độc lập.

Không có thêm bốn ví dụ thực tế để đủ mười. Mỗi bản ghi có câu con, đáp án từng hop, fact ID, chain ID, URL và evidence. Cả sáu đều `DRAFT_UNVERIFIED`, `gold_eligible=false`, `released=false`; không có quyết định reviewer hay gold.

## Chất lượng và giới hạn

Đã đối chiếu câu trả lời với object cuối, số hop, fact ID và evidence. Một số đoạn trích cần đọc kèm tiêu đề hoặc đoạn bao quanh để xác định chủ thể; source IDs cục bộ không chứng minh liên kết thực thể Wikidata. Ba file trong `data/raw/batch01_evidence` chỉ lưu **đoạn trích văn bản được xem**, không phải HTML gốc hay toàn trang; thời điểm ghi trên đó là thời điểm ghi nhận sau khi xem, không phải thời điểm máy chủ phát hành. Các bản lưu cũ giữ nguyên.

Không phát hiện mâu thuẫn trực tiếp trong các đoạn được chọn, trừ các bất định đã nêu; chưa kiểm tra toàn bộ nguồn ngoài và không chứng minh tính duy nhất. Nhãn `SINGLE_DOCUMENT_SUFFICIENT` chỉ cần một trang nguồn chứa đủ thông tin, không khẳng định suy luận của người đọc luôn là hai bước. `UNDETERMINED` không có nghĩa chắc chắn multi-document. Không ép những câu chưa giải quyết shortcut vào `KEEP_DRAFT` để tăng số đạt mục tiêu.

Số lượng thấp do bộ nguồn còn hẹp, nhiều trang chứa sẵn cả hai fact, thiếu corpus hoàn chỉnh để kiểm tra shortcut và nhiều quan hệ mới chưa có nguồn/định danh đủ rõ. Để tăng có kiểm soát cần mở rộng theo từng cặp quan hệ đa lĩnh vực, lưu corpus đầy đủ có thể tái lập và kiểm tra từng tài liệu đơn lẻ cùng câu hỏi trước khi gắn nhãn; giữ các trường hợp bất định ở REVISE.

## Kiểm thử

`.\.venv\Scripts\python.exe -m pytest -q` → **57 passed in 2.19s**. Kiểm tra ngoại tuyến JSONL UTF-8, hai hop, fact/evidence ID, đáp án cuối, cờ chưa gold và hash/đoạn lưu mới đều đạt. Không sửa lịch sử review hoặc file pilot cũ.