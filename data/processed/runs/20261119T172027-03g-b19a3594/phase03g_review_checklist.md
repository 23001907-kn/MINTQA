# Checklist review Phase 03G

Chưa có người review, quyết định hoặc timestamp nào được tạo. Đọc trước [phiếu phân xử Nguyễn Du](phase03f_nguyen_du_review.md), hai nguồn fact và hồ sơ mâu thuẫn. Việc source có thể xem được không đồng nghĩa fact đúng.

## Định danh cần xem

- Fact tác giả: `sourcefact_3f8a3855bbdfd99135f5e49b37336b84c5fd2c63c4348cb65c5a6b813c41a23b`; bằng chứng `evidence:sourcefact_3f8a3855bbdfd99135f5e49b37336b84c5fd2c63c4348cb65c5a6b813c41a23b`.
- Fact nơi sinh: `sourcefact_f48ab5612426a7db2281f5959de533a0ebfb28da853c8db6690a040f22473ed2`; bằng chứng `evidence:sourcefact_f48ab5612426a7db2281f5959de533a0ebfb28da853c8db6690a040f22473ed2`.
- Chuỗi: `sourcechain_22ce6b788d4b96535425dc2c64e5db7691f9c15ba892f4a44126b80315de0f69`.

Nguồn: [Wikipedia Truyện Kiều revision 75668390](https://vi.wikipedia.org/wiki/Truy%E1%BB%87n_Ki%E1%BB%81u?oldid=75668390), [Bộ Văn hóa](https://bvhttdl.gov.vn/thong-cao-bao-chi-ky-niem-250-nam-ngay-sinh-dai-thi-hao-nguyen-du-danh-nhan-van-hoa-the-gioi-17652015-7219.htm), và nguồn trái chiều [Wikipedia Nguyễn Du revision 75588684](https://vi.wikipedia.org/wiki/Nguy%E1%BB%85n_Du?oldid=75588684). Kiểm tra nguồn và ngữ cảnh lịch sử trong phiếu, không mặc định Thăng Long lịch sử bằng Hoàng thành hay Hà Nội hiện đại.

## Ghi quyết định

1. Người có thẩm quyền cấu hình danh sách `configs/reviewers_03g.json`: mỗi reviewer được chấp thuận có `reviewer_id`, `active: true` và `authorization_note` không rỗng. Danh sách hiện rỗng. Đây là allowlist cục bộ, không xác thực danh tính; tổ chức phải quản lý quyền ghi file.
2. Reviewer điền `data/review/phase03f_fact_decisions.csv`: review_id duy nhất, reviewer_id, decision, reviewed_at có timezone, rationale, review_version, evidence_reference_ids. Dòng chỉ có target_id và các ô còn lại rỗng nghĩa là chờ; để reference ở dạng mảng JSON, ví dụ `["evidence:sourcefact_...ID đầy đủ..."]`. Decision: APPROVED, REJECTED, NEEDS_CONTEXT hoặc CONFLICTED.
3. Khi hai fact đã được review, điền `data/review/phase03g_chain_decisions.csv`. Chain APPROVED cần `semantic_approval=true`; để đủ điều kiện gold, reviewer còn phải quyết định rõ `historical_accepted`, `answer_identity_accepted`, `conflict_resolved`, `temporal_accepted`, `answer_unambiguous` là `true` chỉ sau khi đã xác minh. `evidence_reference_ids` phải chứa ID bằng chứng của cả hai fact. Không điền true nếu chưa giải quyết.
4. Kiểm tra không ghi lịch sử: `python -m src.review_cli --chains-csv data/review/phase03g_chain_decisions.csv`. Chỉ sau khi người thật điền quyết định, nhập snapshot mới bằng `python -m src.review_cli --chains-csv data/review/phase03g_chain_decisions.csv --commit --output-history data/review/phase03f_history_v1.jsonl`.
5. Với lần review sau, dùng CSV batch mới và `--facts-csv`, `--chains-csv` trỏ tới các file batch đó; không nhập lại các review ID cũ. Khi thay đổi quyết định, điền `supersedes_review_id` là ID gần nhất. Nếu có nhiều snapshot, cung cấp `--history` chính xác; công cụ không tự chọn giữa nhiều snapshot.
6. Sau khi lịch sử và allowlist thật sẵn sàng, xem trước mà không ghi: `python -m src.export_gold_preview --history data/review/phase03f_history_v1.jsonl --output data/candidates/qa_ready_input_preview_reviewed.jsonl --dry-run`. Bỏ `--dry-run` để tạo file mới; công cụ từ chối ghi đè file đã có. Preview chỉ gồm chuỗi đạt điều kiện, `released=false`; không phải phát hành công khai.

Mỗi bước `APPROVED` là quyết định của người thật. Không dùng ví dụ hoặc fixture kiểm thử làm quyết định nghiên cứu. Pipeline chưa xác thực danh tính và không tự quyết định chính sách lịch sử hoặc pháp lý; các lỗi hay thiếu dữ liệu phải được khắc phục trước khi sử dụng.

Nếu bất kỳ fact nào được review lại sau lần phê duyệt chuỗi gần nhất, cần một quyết định phê duyệt chuỗi mới sau quyết định fact đó. Exporter kiểm tra thứ tự lịch sử và không kế thừa phê duyệt chuỗi cũ.
