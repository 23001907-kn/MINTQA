# Batch 02 — QA candidate tiếng Việt

Tạo **8 QA mới**, 16 fact và 8 chain từ 7 trang nguồn được dùng, qua 5 lô nội bộ. Đã mở/đọc ít nhất 14 trang có nội dung trong lúc khảo sát; kết quả tìm kiếm không tính là trang đã mở, hai trang báo lỗi 503/cache miss không được tính thành nguồn dữ liệu. Tổng ở dưới mức 150 trang; số trang được dùng không phải số trang toàn Internet.

Tất cả 2 hop; 0 3 hop. **1 KEEP_DRAFT, 7 REVISE**, 0 REJECT được ghi riêng trong `rejection_stats.json`. Tất cả `DRAFT_UNVERIFIED`, `gold_eligible=false`, `released=false`. Không QA trùng nguyên văn Batch 01; một chain chỉ sinh một QA. Các mẫu REVISE không phải mẫu đạt, và không phải gold.

| Lô nội bộ | QA sau lọc |
|---|---:|
| 1 | 1 |
| 2 | 1 |
| 3 | 2 |
| 4 | 2 |
| 5 | 2 |

Phân bố lĩnh vực: `{'văn học – sân khấu': 1, 'lịch sử': 1, 'văn hóa – khảo cổ': 2, 'khoa học – thiên nhiên': 2, 'địa lý – khảo cổ': 2}`. Phân loại truy xuất: `{'SINGLE_DOCUMENT_SUFFICIENT': 8}`. Mỗi nguồn dùng trong batch chứa đủ hai fact của mẫu tương ứng; các mẫu có shortcut cấp tài liệu, không khẳng định multi-document. Không chứng minh mô hình không thể trả lời trực tiếp, cũng không tự giả định dữ liệu là sai chỉ vì thiếu review.

| Quan hệ | Số mẫu |
|---|---:|
| `SOURCE_IN_COLLECTION → SOURCE_COLLECTION_COUNT` | 1 |
| `SOURCE_ERA_RULER → SOURCE_PERSONAL_NAME` | 1 |
| `SOURCE_NAMED_AFTER_SITE → SOURCE_SITE_DISCOVERER` | 1 |
| `SOURCE_RESEARCH_BEGAN_WITH_EXCAVATION → SOURCE_EXCAVATOR` | 1 |
| `SOURCE_REPORTED_SPECIES → SOURCE_TAXONOMIC_ORDER` | 1 |
| `SOURCE_SCIENTIFIC_NAME_FOR_SPECIES → SOURCE_REDISCOVERED_AT` | 1 |
| `SOURCE_NAMED_AFTER_SITE → SOURCE_SITE_RIVER` | 1 |
| `SOURCE_EXCAVATION_SITE → SOURCE_SITE_DISTRICT` | 1 |

## Ví dụ thực tế

| # | Câu hỏi | Đáp án ứng viên | Chất lượng | Nguồn hai hop |
|---|---|---|---|---|
| 1 | Vở chèo Lý Thánh Tông tuyển hiền thuộc bộ chèo gồm bao nhiêu vở? | 3 vở | REVISE | [Nguồn](https://baotangvanhoc.vn/giai-thuong-ho-chi-minh/dot-1/nha-viet-kich-tao-mat-1930-1993/) |
| 2 | Vị vua dùng niên hiệu Long Chương Thiên Tự có tên thật là gì? | Lý Nhật Tôn | KEEP_DRAFT | [Nguồn](https://baotanglichsu.vn/VI/Articles/3096/15428/nien-hieu-cua-vua-trieu-ly-mang-y-nghia-gi.html) |
| 3 | Theo tư liệu bảo tàng, ai phát hiện khu di tích mà văn hóa Sa Huỳnh được đặt tên theo? | M. Vinet | REVISE | [Nguồn](https://baotanglichsu.vn/vi/Articles/2001/66082/dau-xua-quy-nhon-bai-1-quy-nhon-di-chi-cu-tru-cua-cu-dan-van-hoa-sa-huynh.html) |
| 4 | Theo Bảo tàng Lịch sử Quốc gia, cuộc khai quật khởi đầu việc nghiên cứu văn hóa Óc Eo do ai thực hiện? | L. Malleret | REVISE | [Nguồn](https://baotanglichsu.vn/vi/Articles/3101/68757/van-hoa-oc-eo-mot-nen-van-hoa-co-o-nam-bo.html) |
| 5 | Theo báo VnExpress, cá thể vượn đen má hung được ghi nhận tại xã Hòa Bắc thuộc bộ động vật nào? | bộ linh trưởng | REVISE | [Nguồn](https://vnexpress.net/phat-hien-vuon-den-ma-hung-o-da-nang-4568164.html) |
| 6 | Theo báo VnExpress, loài Tragulus versicolor được tái phát hiện năm 2018 tại vườn quốc gia nào? | Vườn quốc gia Núi Chúa | REVISE | [Nguồn](https://vnexpress.net/phat-hien-nhieu-loai-quy-hiem-o-vuon-quoc-gia-nui-chua-4846895.html) |
| 7 | Theo tư liệu Bảo tàng Lịch sử, di tích đặt tên cho văn hóa Đông Sơn nằm ở vùng sông nào? | sông Mã | REVISE | [Nguồn](https://baotanglichsu.vn/VI/Articles/3099/14397/van-hoa-djong-son-phat-hien-va-nghien-cuu.html) |
| 8 | Theo tư liệu bảo tàng, di tích Óc Eo được L. Malleret khai quật năm 1944 nằm ở huyện nào? | huyện Thoại Sơn | REVISE | [Nguồn](https://baotanglichsu.vn/vi/Articles/3101/68757/van-hoa-oc-eo-mot-nen-van-hoa-co-o-nam-bo.html) |

Không có thêm ví dụ để đủ 15. Mỗi QA JSONL dùng envelope `draft` đúng `QADraft`; bên ngoài giữ chất lượng, lĩnh vực, nhãn retrieval và shortcut. `facts.csv` cho biết fact → URL → đoạn, vị trí và hash; `chains.jsonl` và `mintqa_vi.jsonl` giữ ID và thứ tự. `batch02:` và các nhãn `SOURCE_*` là ID nội bộ, không phải QID/property Wikidata.

## Giới hạn

Dữ liệu là trích xuất thủ công có kiểm tra cấu trúc và nguồn, không phải xác minh con người. Mỗi fact có snapshot **đoạn trích**, hash chỉ của bản trích đó, không phải HTML gốc hay toàn trang; từ file lưu chưa thể chứng minh không có thông tin mâu thuẫn hoặc shortcut ngoài đoạn. Nhiều fact cùng một bài, không chứng minh độc lập nguồn; chưa kiểm tra mọi đáp án hợp lệ. Tài liệu và thời điểm địa giới có thể thay đổi. Các câu sự kiện–loài có nguy cơ không xác định duy nhất, tên đồng nhất hoặc niên đại cần đối chiếu nên giữ REVISE.

Không đạt 100 vì 5 lô có phạm vi biên tập hữu hạn, phần lớn chain hai cạnh trong nguồn hoặc lộ đáp án trong một đoạn, hoặc mơ hồ thực thể/đáp án; không nhân hàng loạt template hay giả dữ liệu để đủ số. Vẫn có nguồn khác có thể khảo sát; chưa kết luận thế giới thiếu nguồn. Muốn mở rộng cần thêm nguồn theo cặp quan hệ đa lĩnh vực, lưu nguyên bản hợp lệ và phân xử ngữ nghĩa trước khi tuyển.

## Kiểm tra

` .\.venv\Scripts\python.exe -m pytest -q `: 57 passed in 3.28s. Các bước kiểm tra định dạng, khóa ngoại, hash đoạn, trạng thái, loại trùng và tái lập được chạy ngoại tuyến từ `curated_input.json`.
