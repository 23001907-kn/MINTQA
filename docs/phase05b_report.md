# Phase 05B — Mở rộng dữ kiện và pilot QA

## Kết quả

- Kiểm tra **3 trang nguồn mới** của Bảo tàng Văn học Việt Nam cho 3 cặp fact; ba trang là ba tài liệu nhưng cùng cơ quan, không giả định độc lập. Ngoài ra sử dụng provenance đã có của mẫu Nguyễn Du ở 05A.
- **6 fact ứng viên mới**, được ghi trực tiếp cùng mỗi `evidence_reference` trong JSONL: subject, quan hệ, object, đoạn trích, URL, vị trí đoạn, ngôn ngữ và trạng thái chưa review. Không có snapshot bytes của 3 trang mới; nguồn được xem qua web, không giả nhận hash hoặc thời gian tải chính xác.
- **3 chuỗi hai hop mới**, 3 QA mới `KEEP_DRAFT`; 1 QA cũ `REVISE` được đưa riêng. Tổng 4 QA: KEEP_DRAFT 3, REVISE 1, REJECT 0 trong các QA mới đã tạo. Sáu QA REJECT 05A không được tuyển lại. Không có mẫu nào là gold hoặc được người review phê duyệt.
- Mỗi dòng JSONL là phong bì `draft` (xác thực bằng `QADraft`) và các trường đánh giá `quality_status`, `quality_checks`. Các ID `source05b:*` là định danh nội bộ xác định từ văn bản, **không phải QID**. Giá trị cuối là literal theo nguồn; chưa khẳng định liên kết thực thể. Không nhập các ID này vào fact registry hay review history.

## QA và nguồn theo từng hop

1. **Tên khai sinh của tác giả Dế Mèn phiêu lưu ký là gì?** → Nguyễn Sen. Hop 1: Dế Mèn phiêu lưu ký → Tô Hoài; hop 2: Tô Hoài → Nguyễn Sen. Nguồn cả hai hop: [Bảo tàng Văn học Việt Nam, bài về Tô Hoài](https://baotangvanhoc.vn/cau-chuyen-nha-van/chu-tich-nuoc-tham-nha-van-to-hoai-nam-vien/), đoạn giới thiệu tác giả và đoạn tiểu sử. Có thể cần xác nhận tên khai sinh và danh tính tác phẩm khi review.
2. **Tác giả truyện ngắn Vợ nhặt qua đời tại đâu?** → Hà Nội. Hop 1: Vợ nhặt → Kim Lân; hop 2: Kim Lân → Hà Nội. Nguồn cả hai hop: [tiểu sử Kim Lân của Bảo tàng Văn học Việt Nam](https://baotangvanhoc.vn/giai-thuong-nha-nuoc/dot-1-giai-thuong-nha-nuoc/nha-van-kim-lan-1921-2007/), mục Tác phẩm và mục Tiểu sử. Danh sách tác phẩm trong tiểu sử là bằng chứng ứng viên, cần người review xác nhận quan hệ tác giả.
3. **Tác giả Bài thơ chim Chơ Rao sinh tại huyện nào?** → huyện Điện Bàn. Hop 1: Bài thơ chim Chơ Rao → Thu Bồn; hop 2: Thu Bồn → huyện Điện Bàn. Nguồn cả hai hop: [bài về Thu Bồn của Bảo tàng Văn học Việt Nam](https://baotangvanhoc.vn/cau-chuyen-nha-van/nha-tho-thu-bon-hanh-trinh-mang-noi-dau-da-cam/), đoạn giới thiệu tác phẩm và đoạn tiểu sử. “Huyện” được giữ theo đúng cách nguồn mô tả nơi sinh, không suy ra địa giới hiện nay.
4. **Tác giả Truyện Kiều qua đời ở đâu?** → Huế. Đây là mẫu 05A `REVISE`, không tính là mẫu KEEP. Nguồn hai hop và cảnh báo ở 05A: [Wikipedia Truyện Kiều](https://vi.wikipedia.org/wiki/Truy%E1%BB%87n_Ki%E1%BB%81u?oldid=75668390), [Wikipedia Nguyễn Du](https://vi.wikipedia.org/wiki/Nguy%E1%BB%85n_Du?oldid=75588684), và [Bộ Văn hóa](https://bvhttdl.gov.vn/thong-cao-bao-chi-ky-niem-250-nam-ngay-sinh-dai-thi-hao-nguyen-du-danh-nhan-van-hoa-the-gioi-17652015-7219.htm). Bản 05A JSONL bị lỗi dấu tiếng Việt ở một số trường; câu trong bản này được khôi phục theo báo cáo 05A, file 05A không sửa.

Mỗi draft có hai câu hỏi con và đáp án từng bước. Chỉ có bốn ví dụ thực tế, không tạo mẫu thứ năm để đạt chỉ tiêu.

## Kiểm tra và hạn chế

- Các fact mới là trích xuất nguồn, không phải facts Wikidata đã xác nhận. Tên quan hệ `SOURCE_BIRTH_NAME`, `SOURCE_BIRTH_DISTRICT` là nhãn nội bộ; P50 và P20 được dùng với ý nghĩa tác giả và nơi mất. Các ID nội bộ không chứng minh định danh thực thể hoặc giá trị duy nhất.
- Kiểm tra đúng thứ tự fact, object cuối, câu con và việc không nêu tên người trung gian trong câu chính; không thấy quan hệ trực tiếp tác phẩm→đáp án trong hai đoạn bằng chứng được lựa chọn. Điều này không loại trừ một tài liệu khác hoặc kiến thức sẵn có giúp trả lời trực tiếp.
- Mỗi chuỗi mới dùng hai đoạn cùng một tài liệu nên không có xác nhận độc lập; người review cần kiểm tra toàn văn, mâu thuẫn, tên và bối cảnh lịch sử. `answer_ambiguity_status=UNKNOWN_INCOMPLETE_SOURCE_SET` cho cả ba mẫu. Không đánh dấu nguồn là đã xác minh.
- Bộ này thiên về văn học; ba mẫu cùng bắt đầu bằng quan hệ tác phẩm–tác giả dù khác loại đáp án. Chưa có mẫu lịch sử/di sản đạt điều kiện trong đợt kiểm tra hẹp; không khẳng định chúng không tồn tại.
- Không có bản sao trang mới và hash nên tính tái lập nội dung khi trang thay đổi còn hạn chế. Cần lưu snapshot đúng chính sách nguồn và kiểm tra quan hệ nguồn–fact trước khi đưa vào quy trình review chính thức.

## Kiểm thử

`.\.venv\Scripts\python.exe -m pytest -q` → **57 passed in 1.93s**. Đã xác thực 4 `QADraft`, kiểm tra phép chiếu QASample ở trạng thái `pending`. Không đổi code, schema hoặc review history, không tạo gold.