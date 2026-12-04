# Phase 03F: bàn giao phân xử và chuẩn bị gold pilot

## Trạng thái

Có hai fact nguồn và một chuỗi hai hop có thể đưa người thật kiểm tra. Tất cả quyết định của con người đều để trống; 0 fact và 0 chuỗi được phê duyệt, 0 chuỗi đủ điều kiện gold. `qa_ready_input_preview.jsonl` là file rỗng. `src.gold_policy.eligibility` mô tả các điều kiện tương lai và được kiểm thử bằng fixture tổng hợp; nó chưa nối với exporter thực. `src.review_import.qa_eligible` vẫn trả false và cờ phát hành mặc định tắt. Không được coi có nguồn chính phủ hay Wikipedia là phê duyệt.

## Nguồn và địa danh

Phiếu `review_packets/phase03f_nguyen_du_review.md` đối chiếu hai claim nguồn, statement Wikidata, nguồn Bộ Văn hóa, Cục Di sản và Báo Chính phủ. Báo Chính phủ được tải sau khi kiểm tra robots.txt; bản HTML và metadata nguồn ở `data/raw/phase03f_sources/`, SHA-256 `a8072343b2cde21ccc98fe864f38d160eeb47c2cbce411b47222f1d5f59f7a8d`. Cục Di sản hiển thị qua công cụ tra cứu, nhưng robots.txt trả 404 nên pipeline không tải trang và không có hash bản gốc. Các nguồn bổ sung không được khẳng định là độc lập về mặt biên soạn.

Q10825974 mô tả Thăng Long là kinh đô Đại Việt; Q206219 mô tả khu Hoàng thành; Q1858 là Hà Nội hiện đại. Không đủ cơ sở trong hồ sơ để tự động gán một QID cho cụm nguồn “kinh thành Thăng Long”. Đáp án gốc tiếp tục `ENTITY_LINKING_PENDING` và vẫn cho phép người review xem xét. Điều kiện định danh đáp án cho gold chưa được reviewer thông qua.

## Cách ghi và nhập quyết định

1. Đọc phiếu phân xử và các claim Phase 03E. Trong `data/review/phase03f_fact_decisions.csv` và `phase03f_chain_decisions.csv`, một dòng chỉ có `target_id`, các ô quyết định trống có nghĩa là đang chờ và được dry-run bỏ qua.
2. Người review tự điền review_id duy nhất, reviewer_id, decision (APPROVED / REJECTED / NEEDS_CONTEXT / CONFLICTED), reviewed_at có múi giờ, rationale và review_version. `evidence_reference_ids` là mảng JSON, ví dụ `["evidence:sourcefact_..."]`, dùng ID đầy đủ `evidence:` cộng với `target_id` của fact nguồn. Cần ít nhất một reference đã được index cho mọi quyết định. Mỗi fact phải được phê duyệt trước khi phê duyệt chuỗi; với chain APPROVED, reviewer còn phải tự điền `semantic_approval` là `true` và dẫn reference hợp lệ.
3. Kiểm tra không ghi lịch sử: `python -m src.review_cli`. Sau khi review thực tế xong, tạo một snapshot lịch sử mới bằng `python -m src.review_cli --commit --output-history data/review/phase03f_history_v1.jsonl`. Công cụ từ chối ghi đè. Với lần sau, truyền `--history` của snapshot trước và `--output-history` là đường dẫn mới. Khi quyết định thay đổi, điền `supersedes_review_id` bằng review ID gần nhất để tránh xung đột im lặng. Caller chịu trách nhiệm chọn đúng lịch sử mới nhất; không có khóa đồng thời hoặc xác thực danh tính reviewer.
4. Công cụ kiểm tra định dạng, ID và provenance, không tự xác định nguồn đúng. Chưa có quy trình xuất gold được nối với lịch sử; preview vẫn rỗng cho đến khi chính sách danh tính đáp án, phân xử lịch sử và xuất được triển khai và phê duyệt.

## Mở rộng có kiểm soát

Đã tìm nguồn về Lục Vân Tiên → Nguyễn Đình Chiểu và thông tin ngày sinh của tác giả trên Báo Chính phủ; Wikidata có Q6711794 cho tác phẩm. Tuy nhiên chưa lưu và kiểm tra đầy đủ hai claim nguồn, liên kết, provenance và tính độc lập, nên **không tạo chuỗi bổ sung**. Một kết quả về Hồ Xuân Hương thiếu cặp claim đã được kiểm tra theo cùng tiêu chuẩn. Đây là tìm kiếm hữu hạn, không phải kết luận không tồn tại ứng viên khác.

## Kiểm tra và tái lập

Baseline 40 tests; kết quả sau thay đổi: 43 passed. `python -m src.review_cli` chạy dry-run với 0 quyết định. `python -m src.phase03f --run-only` tạo run riêng; bốn file dữ liệu có hash trùng với run ban đầu trên cùng input. Run gốc: `data/processed/runs/20261119T170803-03f-55277375/`. Manifest có hash input, cấu hình và output. Không có câu hỏi QA, bản phát hành chính thức hoặc quyết định người review được tạo.

Kết luận: kỹ thuật NEEDS_REVISION do chưa có nhập review được xác thực người thật, chọn lịch sử đồng thời và exporter gold; nghiên cứu REVIEW_PENDING do còn mâu thuẫn nguồn và định danh địa danh chưa được phân xử.
