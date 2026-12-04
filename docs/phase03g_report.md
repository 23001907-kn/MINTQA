# Phase 03G: review handoff và gold preview

## Hiện trạng

Có hai fact nguồn và một chuỗi hai hop chờ phân xử. Không có review history thực hay reviewer được ủy quyền trong cấu hình. Số fact được phê duyệt, chuỗi được phê duyệt và chuỗi đủ điều kiện gold đều bằng 0. File `data/candidates/qa_ready_input_preview.jsonl` gốc vẫn rỗng. Không có câu hỏi QA hoặc phát hành công khai.

Nguồn Bộ Văn hóa, khối văn bản 87 của HTML đã lưu, cũng nêu Truyện Kiều là tác phẩm của Nguyễn Du, ngoài trường tác giả Wikipedia revision 75668390. Hai nguồn là hai tài liệu để đối chiếu; chưa xác định chúng độc lập về biên soạn. Về nơi sinh, hồ sơ vẫn cần phân xử Thăng Long so với claim P19 Hà Tĩnh; không tự động đổi Wikidata.

## Thay đổi kỹ thuật

`src/review_cli.py` kiểm tra CSV không ghi mặc định, import riêng bằng `--commit`, lưu snapshot lịch sử mới không ghi đè và yêu cầu supersession khi thay đổi quyết định. Nếu có một snapshot thì tự tìm; nếu có nhiều snapshot phải chọn rõ `--history`. Reviewer phải được quản lý trong `configs/reviewers_03g.json`; danh sách ban đầu rỗng. Không có xác thực danh tính hay khóa đồng thời giữa nhiều người vận hành.

`src/export_gold_preview.py` đọc và xác thực lịch sử, kiểm tra allowlist reviewer, ID và chiều nối fact/chain, hash/văn bản nguồn lưu, fact approvals, chain semantic approval và xác nhận lịch sử, địa danh, thời gian, mâu thuẫn, tính xác định của đáp án. Chỉ khi reviewer thật đã xác nhận đầy đủ, exporter mới có thể tạo một preview candidate vào đường dẫn mới; luôn ghi `released=false` và không phát hành. Nhãn nguồn được biểu diễn bằng ID địa điểm source-native ổn định, không tự gán QID. Quyết định review là dữ liệu khai báo của reviewer; phần mềm không thể tự xác định sự thật hoặc xác thực danh tính người nhập.

Cần hoàn tất các điều kiện review thực tế và có chính sách tổ chức quản lý reviewer, lịch sử và phát hành trước khi dùng preview cho nghiên cứu gold. Xem `review_packets/phase03g_review_checklist.md` để biết từng trường và các lệnh kiểm tra, nhập, xuất. `phase03g_chain_decisions.csv` bổ sung các xác nhận cần thiết; file Phase 03F cũ không bị ghi đè.

## Kiểm thử và thực thi

Trước thay đổi: 43 passed. Sau thay đổi: 49 passed. Các kiểm thử dương tính cho exporter dùng dữ liệu giả lập trong `tests/` và không ghi quyết định vào dữ liệu nghiên cứu. Lệnh `python -m src.review_cli --chains-csv data/review/phase03g_chain_decisions.csv` và `python -m src.export_gold_preview --output data/candidates/qa_ready_input_preview_reviewed.jsonl --dry-run` đều cho 0 quyết định / 0 gold. Bản preview thật không được ghi đè. Nguồn đã lưu được kiểm tra hash cho hai claim.

## Tìm kiếm bổ sung hạn chế

Đã rà nguồn Báo Chính phủ về Lục Vân Tiên, Nguyễn Đình Chiểu và ngày sinh. Tuy nhiên chưa hoàn tất lưu trữ, liên kết và đối chiếu độc lập cho cả hai quan hệ nên chưa thêm chuỗi thực. Không có kết luận tìm kiếm đầy đủ. Chưa bắt đầu Phase 04.

