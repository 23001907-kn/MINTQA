# Phiếu quyết định Human Review Gate 01B

**Trạng thái:** 0 fact và 0 chuỗi được phê duyệt, 0 chuỗi đủ điều kiện gold. Người nghiên cứu đã chọn **NEEDS_CONTEXT** cho fact A như một ý định, chưa nhập thành quyết định quy được cho người review. Lý do cụ thể chưa được cung cấp. Khuyến nghị dưới đây không phải quyết định của người review.

## Fact A — tác giả

- ID: `sourcefact_3f8a3855bbdfd99135f5e49b37336b84c5fd2c63c4348cb65c5a6b813c41a23b`. Truyện Kiều (`Q1301168`) — tác giả `P50` → Nguyễn Du (`Q313322`). Evidence: `evidence:sourcefact_3f8a3855bbdfd99135f5e49b37336b84c5fd2c63c4348cb65c5a6b813c41a23b`.
- [Wikipedia revision 75668390](https://vi.wikipedia.org/wiki/Truy%E1%BB%87n_Ki%E1%BB%81u?oldid=75668390): wikitext dòng 7, `tác giả = [[Nguyễn Du]]`, là trường tác giả trực tiếp. Nội dung SHA-256 `289587366b854fde2d829b6a6d88621257db9f3d3193f27238776318e3e33109`, lấy lúc `2026-11-19T10:14:52.541025+00:00`.
- [Bộ Văn hóa, Thể thao và Du lịch](https://bvhttdl.gov.vn/thong-cao-bao-chi-ky-niem-250-nam-ngay-sinh-dai-thi-hao-nguyen-du-danh-nhan-van-hoa-the-gioi-17652015-7219.htm), khối văn bản 87: “Truyện Kiều” của Nguyễn Du, nguyên tên “Đoạn trường tân thanh”. Bản lưu `data/processed/runs/20261119T165546-03e-29c5c6ac/ministry_source.html`, SHA-256 `426a6ae84e20a6a81107aba01a61a7445a63c2fedc6af9bf6c60bc8a090f60aa`, lấy lúc `2026-11-19T16:55:49.303602+00:00`.
- [Q1301168](https://www.wikidata.org/wiki/Q1301168) và [Q313322](https://www.wikidata.org/wiki/Q313322) có tên tương ứng tác phẩm và nhân vật; Wikidata statement `Q1301168$60E0C597-77E9-46E9-B55D-4E9505DABA51`. Chưa chứng minh hai tài liệu được biên soạn độc lập. Chưa thấy mâu thuẫn tác giả trong các đoạn trên.
- **Chưa chắc chắn:** chưa biết lý do ban đầu của NEEDS_CONTEXT. Bằng chứng làm rõ quan hệ tác giả và tên tác phẩm, nhưng không chứng minh nguồn độc lập hoặc giải quyết một mối lo chưa được nêu. CSV có rationale dự thảo, không được gán là lý do thật của người nghiên cứu.
- **Khuyến nghị:** người review xem nguyên văn, QID và nêu chính xác điều còn vướng, rồi cân nhắc lại. Lựa chọn của người thật: `APPROVED`, `REJECTED`, `NEEDS_CONTEXT`, `CONFLICTED`; chưa ghi quyết định.

## Fact B — nơi sinh

- ID: `sourcefact_f48ab5612426a7db2281f5959de533a0ebfb28da853c8db6690a040f22473ed2`. Nguyễn Du (`Q313322`) — nơi sinh `P19` → **“kinh thành Thăng Long”**, nhãn nguyên văn, chưa xác nhận QID. Evidence: `evidence:sourcefact_f48ab5612426a7db2281f5959de533a0ebfb28da853c8db6690a040f22473ed2`.
- Nguồn Bộ và bản lưu nêu trên, khối 81: “Nguyễn Du (1765-1820), sinh tại kinh thành Thăng Long”, nêu trực tiếp nơi sinh.
- [Báo Điện tử Chính phủ, 04/12/2013](https://baochinhphu.vn/to-chuc-ky-niem-250-nam-ngay-sinh-dai-thi-hao-nguyen-du-102154755.htm): nêu sinh ở Thăng Long và quê cha ở Tiên Điền. Bản lưu `data/raw/phase03f_sources/government.html`, SHA-256 `a8072343b2cde21ccc98fe864f38d160eeb47c2cbce411b47222f1d5f59f7a8d`, lấy lúc `2026-11-19T17:04:11.254508+00:00`.
- [Cục Di sản văn hóa](https://dsvh.gov.vn/ky-niem-250-nam-ngay-sinh-dai-thi-hao-nguyen-du-1765-2015-1132): kết quả tra cứu mô tả sinh ở Thăng Long, quê Tiên Điền, Nghi Xuân, Hà Tĩnh. Không có bản lưu hoặc hash trong hồ sơ; truy cập trực tiếp bị hạn chế, cần kiểm tra lại nguyên văn.
- **Mâu thuẫn cần giữ nguyên:** Wikidata `Q313322 —P19→ Q33351` (Hà Tĩnh), statement `q313322$EE1B5E4F-AB08-47B7-ABE0-A0ADEC6ED2B8`, fact `fact_7670792ca100e841e32747e7a811aeef1358c5a8b2a47aa1f5a0047ea142adf8`. [Wikipedia Nguyễn Du revision 75588684](https://vi.wikipedia.org/wiki/Nguy%E1%BB%85n_Du?oldid=75588684) có các đoạn nói nơi sinh là Tiên Điền/Hà Tĩnh và Hà Nội. Không sửa các phát biểu nguồn.
- **Phân tích:** nơi sinh, quê cha và nơi từng cư trú là những quan hệ khác nhau. Nhưng Wikidata nêu trực tiếp nơi sinh Hà Tĩnh nên không thể coi mâu thuẫn đã giải quyết chỉ bằng phân biệt quê quán. Các nguồn tiếng Việt trên nghiêng về Thăng Long; tính độc lập nguồn và khác biệt địa giới lịch sử chưa được chứng minh đầy đủ.
- **Khuyến nghị:** người review đối chiếu thuận/nghịch, đánh giá nơi sinh và cách xử lý mâu thuẫn. Rationale gợi ý cần kiểm tra: Bộ nêu nơi sinh, Chính phủ phân biệt quê cha; Wikidata và một đoạn Wikipedia cần phân xử. Lựa chọn: `APPROVED`, `REJECTED`, `NEEDS_CONTEXT`, `CONFLICTED`; chưa ghi quyết định.

## Định danh địa điểm lịch sử

[Q10825974](https://www.wikidata.org/wiki/Q10825974) mô tả Thăng Long lịch sử; [Q206219](https://www.wikidata.org/wiki/Q206219) là Hoàng thành Thăng Long; [Q1858](https://www.wikidata.org/wiki/Q1858) là Hà Nội. Chưa có căn cứ coi các thực thể và phạm vi tương đương. Chưa chọn QID thay thế. Giữ nhãn nguồn “kinh thành Thăng Long”, URL Bộ và trạng thái `ENTITY_LINKING_PENDING`; người review ghi diễn giải lịch sử, ứng viên và nhận xét trong rationale/hồ sơ.

Exporter có thể tạo ID `source-location:` ổn định từ claim và nhãn khi đủ điều kiện phê duyệt; biểu diễn `source_native_location` giữ nhãn và bối cảnh không khẳng định danh tính Wikidata, với trạng thái `REVIEWER_ACCEPTED_SOURCE_NATIVE`. Đây là biểu diễn sau phê duyệt, không tự giải quyết danh tính hay gán QID; evidence và URL truy ngược qua fact.

## Chuỗi hai bước

- ID `sourcechain_22ce6b788d4b96535425dc2c64e5db7691f9c15ba892f4a44126b80315de0f69`: Truyện Kiều → tác giả Nguyễn Du → nơi sinh “kinh thành Thăng Long”. Hai evidence ID, URL, đoạn và provenance ở các mục fact bên trên.
- Cấu trúc hai hop nối qua Q313322 có ý nghĩa; tác giả cần thiết cho phép ghép quan hệ dự định, nhưng điều đó không chứng minh câu hỏi tương lai không có đường tắt hay đáp án duy nhất. Không cần hai quan hệ xảy ra đồng thời: tác giả có nơi sinh trước khi viết tác phẩm. Reviewer vẫn cần đánh giá và xác nhận điều kiện thời gian theo biểu mẫu.
- Tính hợp lý ngữ nghĩa, sự đúng lịch sử, sự duy nhất của tác giả/nơi sinh và danh tính đáp án cần người thật xác nhận. Chuỗi phụ thuộc fact B đang có phát biểu trái chiều; đáp án địa danh lịch sử có thể mơ hồ. Không tìm thấy chuỗi thay thế hai hop có đầy đủ bằng chứng nguồn kiểm tra được trong tập review hiện có.
- **Khuyến nghị:** chỉ xem xét chuỗi sau khi hai fact được quyết định; kiểm tra ngữ nghĩa, lịch sử, đáp án, mâu thuẫn và thời gian. Rationale gợi ý: giải thích phép ghép, cách hiểu địa điểm và cách phân xử phát biểu trái chiều. Cấu trúc hợp lệ không chứng minh tính đúng sự thật. Lựa chọn: `APPROVED`, `REJECTED`, `NEEDS_CONTEXT`, `CONFLICTED`; chưa ghi quyết định và chưa đủ điều kiện gold.

| Mục | Dữ liệu gốc và bằng chứng | Suy luận phần mềm | Người thật cần quyết định |
|---|---|---|---|
| A | Wikipedia và Bộ nêu tác giả | Liên kết tác phẩm–người | Độ đủ chứng cứ, lý do NEEDS_CONTEXT |
| B | Bộ và Chính phủ nêu Thăng Long; Wikidata P19 nêu Hà Tĩnh | Giá trị địa điểm nguyên văn, chưa có QID | Nơi sinh, mâu thuẫn, diễn giải địa danh |
| Chuỗi | Hai fact dùng chung Q313322 | Ghép hai cạnh có cấu trúc | Ngữ nghĩa, lịch sử, đáp án, mâu thuẫn và thời gian |

## Các bước dành cho người review

Chạy PowerShell tại gốc repo; `python` là Python trong môi trường đã cài dự án. Không chạy `--commit` trước khi có quyết định thật; không sửa lịch sử cũ.

1. Người có thẩm quyền thêm reviewer thật vào `configs/reviewers_03g.json` dưới `authorized_reviewers`: mỗi đối tượng có `reviewer_id`, `active: true`, `authorization_note` không rỗng. Danh sách hiện rỗng; allowlist cục bộ không xác thực danh tính.
2. Điền `data/review/review_gate_01b_proposed_decisions.csv`: `review_id` duy nhất, `reviewer_id` thật, `reviewed_at` có múi giờ, `review_version`, rationale do người thật xác nhận. Dòng A dự thảo chưa hợp lệ. Thêm dòng B vào cùng file nếu thực sự đã quyết định; `evidence_reference_ids` là mảng JSON ID đầy đủ. Trong `data/review/phase03g_chain_decisions.csv` chỉ điền khi đã kiểm tra; `APPROVED` cần `semantic_approval=true`, để đủ điều kiện preview cần `historical_accepted`, `answer_identity_accepted`, `conflict_resolved`, `temporal_accepted`, `answer_unambiguous` đều `true` sau khi đã kiểm tra; dẫn cả hai evidence ID. Chỉ xác nhận giải quyết mâu thuẫn khi thực sự đã phân xử.
3. Sau khi hoàn thiện các dòng có quyết định, kiểm tra không ghi lịch sử:

```powershell
python -m src.review_cli --facts-csv data/review/review_gate_01b_proposed_decisions.csv --chains-csv data/review/phase03g_chain_decisions.csv
```

4. Chỉ khi người thật cho phép nhập, tạo snapshot mới; lệnh ghi lịch sử này chưa được thực hiện:

```powershell
python -m src.review_cli --facts-csv data/review/review_gate_01b_proposed_decisions.csv --chains-csv data/review/phase03g_chain_decisions.csv --commit --output-history data/review/phase03f_history_v1.jsonl
```

5. Xem snapshot đã tạo: `Get-Content -Encoding UTF8 data/review/phase03f_history_v1.jsonl`. Lần sau dùng CSV batch mới, không nhập lại review ID cũ; khi đổi quyết định, điền `supersedes_review_id` gần nhất. Khi có nhiều snapshot phải chỉ định `--history` đúng; output là snapshot mới. Nếu fact được review lại sau phê duyệt chuỗi, chuỗi cần review lại sau fact.
6. Sau khi có snapshot trên, kiểm tra preview không ghi file:

```powershell
python -m src.export_gold_preview --history data/review/phase03f_history_v1.jsonl --output data/candidates/qa_ready_input_preview_reviewed.jsonl --dry-run
```

`gold_eligible` là điều kiện preview theo mã hiện tại, không phải phát hành gold; `released` vẫn bằng 0. Tên snapshot chỉ là dự kiến, dùng đường dẫn thật nếu khác.

**Điều kiện còn chặn:** reviewer thật được cấp quyền; quyết định hợp lệ có provenance và thời gian; hai fact được phê duyệt trước chuỗi; chuỗi được phê duyệt với đủ xác nhận; mâu thuẫn và danh tính đáp án được phân xử; bản lưu vượt kiểm tra toàn vẹn; lịch sử nhất quán. A chỉ ở NEEDS_CONTEXT không đủ. Không tạo câu hỏi hoặc dữ liệu gold ở bước chuẩn bị.