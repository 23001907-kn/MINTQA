# Phase 04B — Phân tích loại chuỗi

Phase 04A dựa vào nhãn heuristic `SEMANTICALLY_PLAUSIBLE`: chỉ 2 trong 793 chuỗi 2–3 hop có nhãn này; một bị loại do mâu thuẫn nơi sinh. Nhãn `SEMANTICALLY_AMBIGUOUS` không đồng nghĩa sai cấu trúc. Chuỗi nguồn Thăng Long riêng cũng có mâu thuẫn. Từ đó Phase 04A còn 1 mẫu.

Tập phân tích gồm 794 chuỗi phân biệt: 793 từ Phase 03B và một chuỗi source-first; 38 evidence-first đều trùng ID Phase 03B. Mỗi chuỗi không chọn có đúng một lý do chính theo thứ tự kiểm tra trong mã; lý do thứ cấp chỉ là cảnh báo, không cộng vào tổng loại. File JSON ghi từng ID. Không có bằng chứng không bị gọi là mâu thuẫn hay sai cấu trúc.

| Lý do chính | Số chuỗi |
|---|---:|
| `excessive_redundancy_pattern_cap` | 35 |
| `known_contradiction` | 38 |
| `structural_shortcut` | 103 |
| `unsupported_composition_or_template` | 611 |

- A: 787 chuỗi không được chọn theo chính sách pilot (bao gồm các trường hợp giới hạn template và lặp; không đồng nghĩa không phù hợp về bản chất).
- B: 7 chuỗi có thể làm draft nhưng chưa đủ điều kiện gold.
- C: 0 chuỗi được khẳng định sẵn sàng review đầy đủ; các draft cần kiểm tra chứng cứ trước, đây là phân loại bảo thủ chứ không phải kết luận không thể review.

Các pattern thiếu template được gộp với pattern chưa có quy tắc ngữ nghĩa; không khẳng định từng pattern chắc chắn sai. Thứ tự kiểm tra quyết định lý do chính, không suy ra tần suất nguyên nhân duy nhất.
