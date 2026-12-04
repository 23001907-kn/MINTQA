# Phase 08 — Pilot QA nhiều tài liệu

## Phạm vi và kết quả

Có **1 QA mới** với 2 fact nguồn và 1 chain mới. QA này có nhãn cấu trúc `STRUCTURAL_2_HOP`, nhãn truy xuất `MULTI_DOCUMENT_SUPPORTED` **trong corpus tám tài liệu được mô tả bên dưới**, và `quality_status=REVISE`. Không có mẫu mới `KEEP_DRAFT` hoặc `REJECT` được xuất; không phát sinh gold. Mục tiêu 5–10 chưa đạt, không nhân bản một câu để đủ số lượng.

Năm QA cũ được sao sang `data/drafts/mintqa_vi_pilot_relabelled_08.jsonl` với cả nhãn cấu trúc và nhãn truy xuất: **5 `SINGLE_DOCUMENT_SUFFICIENT`**, 0 `MULTI_DOCUMENT_SUPPORTED`, 0 `UNDETERMINED`. Tệp pilot cũ không sửa. Nhãn `NO_SINGLE_DOCUMENT_CONTAINS_BOTH` mâu thuẫn với mô tả Phase 07 được bỏ khỏi bản sao; khuyến nghị Phase 07 được giữ riêng. Điều này không phải thay đổi quyết định của reviewer.

Tính riêng QA mới: 1 `MULTI_DOCUMENT_SUPPORTED`, 0 `SINGLE_DOCUMENT_SUFFICIENT`, 0 `UNDETERMINED`. Tổng hai file: 1 multi-document và 5 single-document. Mỗi mẫu vẫn `DRAFT_UNVERIFIED`, `gold_eligible=false`, `released=false`.

## Corpus và giới hạn kiểm tra

Corpus được cấp cho mẫu mới có **8 tài liệu**: sáu bản văn bản hiển thị đã lưu ở `data/raw/phase05c_rendered/source_01.txt` đến `source_06.txt`, cùng hai trang mới bên dưới. Danh sách URL, đường dẫn và hash tại `data/raw/phase08_evidence/corpus_manifest.json`. Sáu tài liệu cũ là kết quả hiển thị công cụ web, có thể không phải toàn bộ trang gốc. Hai trang mới đã được đọc/tra cứu trong giao diện web nhưng chỉ lưu **đoạn bằng chứng ngắn**, không lưu HTML hay toàn bộ trang. Do đó không thể tái lập đầy đủ phép kiểm tra không có shortcut chỉ từ các file snapshot; trang gốc có thể thay đổi. Nhãn multi-document là kết luận thăm dò cần người thật kiểm tra lại trên corpus đóng băng đầy đủ, không phải chứng minh tuyệt đối.

Ngoài tám tài liệu trong corpus, đã xem hai trang mới về trống Hoàng Hạ và lịch sử phát hiện Đông Sơn để thăm dò. Hai trang này không được đưa vào corpus tám tài liệu của câu Sang thu. Như vậy đã xem tổng cộng **10 trang/tài liệu phân biệt** cho công việc này, trong đó **4 trang mới** được mở, dưới giới hạn 20. Các kết quả tìm kiếm chưa mở không được tính là tài liệu corpus. Không tuyên bố các tài liệu từ cùng tổ chức là nguồn độc lập.

## Candidate thực tế duy nhất

**Câu hỏi:** Tác giả bài thơ Sang thu sinh năm nào?  
**Đáp án ứng viên:** 1942.

1. Sang thu → tác giả → Hữu Thỉnh. [Báo Quân đội nhân dân](https://ct.qdnd.vn/van-hoc-nghe-thuat/tro-chuyen-voi-sang-thu-523992), L50, nói bài thơ Sang thu của Hữu Thỉnh.
2. Hữu Thỉnh → năm sinh → 1942. [Bảo tàng Văn học Việt Nam](https://baotangvanhoc.vn/giai-thuong-nha-nuoc/dot-1-giai-thuong-nha-nuoc/nha-tho-huu-thinh-2/), L32, nêu ngày sinh năm 1942.

Câu hỏi con: “Ai là tác giả bài thơ Sang thu?” → Hữu Thỉnh; “Hữu Thỉnh sinh năm nào?” → 1942. Hai fact ID, chain ID, evidence ID và thông tin nguồn có trong JSONL. ID `source08:` là ID cục bộ từ nội dung, không phải QID. Hai văn bản cùng nhắc tên Hữu Thỉnh, nhưng định danh chưa được người thật đối chiếu. Năm sinh là đáp án ứng viên từ ngày trong nguồn, chưa chứng minh duy nhất trên mọi nguồn.

| Kiểm tra theo corpus | Kết quả và giới hạn |
|---|---|
| Chỉ tài liệu A | Nêu Sang thu → Hữu Thỉnh; phép tìm trong văn bản web không thấy `1942`, nên chưa tìm được đáp án năm sinh. |
| Chỉ tài liệu B | Nêu Hữu Thỉnh sinh năm 1942; phép tìm không thấy `Sang thu`, nên chưa tìm được mối liên hệ với bài thơ. |
| A + B | Ghép tên Hữu Thỉnh để suy ra 1942. Đây là kết nối theo văn bản, chưa phải xác minh định danh. |
| Sáu tài liệu cũ | Rà từ khóa trên sáu bản hiển thị: không thấy `Sang thu` hoặc `1942`; một tài liệu nhắc Hữu Thỉnh nhưng không nêu năm sinh. Không loại trừ shortcut dùng diễn đạt khác hoặc phần bị công cụ web rút gọn. |

Phân loại `MULTI_DOCUMENT_SUPPORTED` chỉ phản ánh bằng chứng đã xem trong corpus được định nghĩa, không chứng minh mô hình không biết năm sinh hoặc Internet không có một trang trả lời trực tiếp. Giữ `REVISE` cho đến khi lưu được bản nguồn đầy đủ có thể tái lập, kiểm tra shortcut ngữ nghĩa và reviewer đối chiếu định danh cùng đáp án.

## Các trường hợp loại khỏi mở rộng

Ứng viên trống Hoàng Hạ → văn hóa Đông Sơn → năm phát hiện văn hóa tưởng như cần hai trang mới, nhưng `source_06` của corpus cũ vừa nêu năm 1924 vừa nhắc trống Hoàng Hạ trong ngữ cảnh Đông Sơn. Vì vậy không khẳng định cần hai tài liệu; không đưa ứng viên đó vào JSONL. Nó là một ý tưởng đã khảo sát bị loại, không phải thêm một QA mới `REJECT` trong file kết quả.

Năm mẫu cũ đều single-document trong corpus gốc; đặc biệt Trang Đông Sơn chứa cả mốc tồn tại văn hóa lẫn nhắc trống Ngọc Lũ. Niên đại **văn hóa** khác niên đại **hiện vật**. Nhan đề Thu Bồn “Bài thơ chim Chơ Rao” và “Bài ca chim Chơ rao” chưa được phân xử; địa danh huyện Điện Bàn chỉ giữ theo cách nguồn lịch sử nêu, không tự đồng nhất địa giới hiện nay. Không dùng lại mẫu REJECT.

## Kiểm thử và bước còn lại

`.\.venv\Scripts\python.exe -m pytest -q`: **57 passed in 2.99s**. Đã đọc lại JSONL UTF-8, kiểm tra hai fact, hai câu con, đáp án cuối, hai URL khác nhau, cờ chưa gold, hash tám file lưu và năm bản sao single-document. Kiểm tra hash các đoạn A/B không chứng minh được nội dung ngoài đoạn.

Bước cần thiết trước khi xem đây là dữ liệu kiểm thử multi-document: lưu bản sao đầy đủ hợp lệ của corpus, kiểm tra mọi tài liệu đơn lẻ bằng tìm kiếm và đọc ngữ nghĩa, xác nhận danh tính và nguồn với reviewer, rồi tuyển thêm các chain khác lĩnh vực. Không mở rộng dữ liệu khi chưa có đủ bằng chứng.