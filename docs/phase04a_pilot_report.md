# Phase 04A — Pilot QA tiếng Việt

## Phạm vi và kết quả

- Nguồn sàng lọc chính: toàn bộ 1.423 chuỗi `chain_candidates_03b.jsonl`, gồm 793 chuỗi 2–3 hop (293 chuỗi 2 hop, 500 chuỗi 3 hop). Xem thêm 38 chuỗi `evidence_first_chains.jsonl` cùng các ID đã có trong tập này và 1 chuỗi `source_first_chains.jsonl` riêng: **794 chuỗi 2–3 hop phân biệt** được đối chiếu. Các chuỗi 1 và 4 hop ngoài phạm vi.
- Sàng lọc bảo thủ dùng nhãn Phase 03B: cấu trúc hợp lệ, ngữ nghĩa `SEMANTICALLY_PLAUSIBLE`, không ghi nhận nhiều đáp án hoặc fact xung đột, thời gian `NOT_REQUIRED`/`COMPATIBLE`, có đường đi và đáp án. Có 2 chuỗi thỏa các nhãn này trong 793 chuỗi; kiểm tra hồ sơ mâu thuẫn về sau loại chuỗi P50→P19 nêu nơi sinh Hà Tĩnh. Chuỗi source-first P50→P19 nêu Thăng Long cũng loại do cùng mâu thuẫn chưa phân xử. Kết quả còn **1** chuỗi dự thảo P50→P20. Đây là bộ lọc bảo thủ; không khẳng định các chuỗi khác sai, hoặc chỉ có duy nhất một chuỗi khả thi sau review sâu.
- QA draft thực tế: **1**. Có **0** mẫu đã xác minh đủ chứng cứ; **1** mẫu chưa xác minh. Không có gold, không có phê duyệt tự động.
- Bản nháp: `data/drafts/mintqa_vi_pilot.jsonl`. Không ghi vào dataset chính thức.

## Ví dụ thực tế duy nhất

**Hỏi:** Tác giả của Truyện Kiều mất ở đâu?  
**Đáp án dự thảo:** Huế.  
**Bước:** Truyện Kiều → tác giả Nguyễn Du → nơi mất Huế. Hai fact ID, chain ID, hai evidence ID và URL revision nằm trong JSONL.

Không có thêm bốn ví dụ thực tế: dữ liệu sau sàng lọc chỉ cho phép tạo một mẫu, không tạo bản sao hoặc bịa để đủ năm.

## Kiểm tra mẫu

- Các cạnh P50, P20 theo đúng chiều, nối qua Q313322. Đáp án Q36167 là object của fact cuối. Hai câu hỏi con và đáp án tương ứng hai hop. Việc trả lời theo phép ghép đã cho cần xác định tác giả rồi tra nơi mất; chưa chứng minh người đọc không thể biết trực tiếp đáp án.
- Revision Wikipedia về Truyện Kiều có trường tác giả Nguyễn Du. Revision về Nguyễn Du có đoạn `| death_place = [[Huế]]` ở wikitext dòng 12. Tuy nhiên, bộ phân tích Phase 03D đánh dấu hop thứ hai `AMBIGUOUS_EVIDENCE`, chưa phải bằng chứng được review. Không gọi mẫu là có đầy đủ chứng cứ đã xác minh; cần người review đối chiếu ngữ cảnh, danh tính Huế và độ tin cậy nguồn.
- Không có cảnh báo mâu thuẫn cho chuỗi P50→P20 trong hồ sơ hiện có; điều đó không chứng minh không có mâu thuẫn ngoài tập nguồn. Đồ thị chưa đầy đủ nên chưa chứng minh tác giả hay đáp án duy nhất; trường answer_uniqueness ghi rõ UNKNOWN.
- P50→P19 bị loại vì hồ sơ `data/review/contradiction_review.csv` nêu mâu thuẫn nơi sinh; sự kiện nơi mất của mẫu không dựa trên khẳng định nơi sinh. Không xóa hay sửa các claim mâu thuẫn.
- `DRAFT_UNVERIFIED`, `NEEDS_EVIDENCE_AND_HUMAN_REVIEW`, `gold_eligible=false`, không chia tập. Trạng thái draft và các trường fact/evidence bổ sung chưa được `QASample` Phase 01 hỗ trợ: file này là định dạng nháp Phase 04A riêng, không tuyên bố tương thích schema gold. Không gán chứng cứ verified.

## Giới hạn

Bộ 300 fact và 1.423 chuỗi là mẫu hạn chế, không bao phủ đồ thị Wikidata. Nhãn ngữ nghĩa/đa đáp án/thời gian dựa vào heuristic và không thay thế review. Không có xác thực danh tính hay quyết định người review cho mẫu; dữ liệu Wikipedia không tự chứng minh nguồn độc lập. Chưa kiểm tra toàn bộ nguồn bên ngoài hoặc thực hiện crawl mới. Cần xác nhận bằng chứng từng hop, danh tính địa điểm, tính duy nhất và câu hỏi trước khi xét gold.

## Kiểm thử

Chạy `.\.venv\Scripts\python.exe -m pytest -q`: **49 passed in 3.24s**. Kiểm tra ngoại tuyến riêng xác nhận JSON đọc được, chain ID và fact ID khớp, đáp án ID khớp object cuối, số câu hỏi con và evidence ID hợp lệ trong chỉ mục. Kiểm tra này không xác minh chân lý hoặc tính duy nhất của đáp án.