# Phase 04B — Pilot QA

Có 7 bản nháp trên 794 chuỗi được xem xét. Tất cả `DRAFT_UNVERIFIED`, `gold_eligible=false`, `released=false`; không có gold hay dữ liệu phát hành. Phân bố hop: `{'2': 7}`; pattern: `{'P131 -> P36': 3, 'P131 -> P30': 3, 'P50 -> P20': 1}`. Số mẫu đủ chứng cứ đã xác minh: 0; cần bổ sung/kiểm tra bằng chứng: 7; nhiều đáp án đã quan sát: 0; chưa chứng minh tính duy nhất: 7.

Mẫu nơi mất Nguyễn Du giữ lại khi vượt kiểm tra cạnh/đáp án/mâu thuẫn. Evidence P20 là Wikipedia revision 75588684, wikitext dòng 12 `death_place = [[Huế]]`; bộ 03D vẫn gắn `AMBIGUOUS_EVIDENCE`, chưa có người xác minh. Không truy xuất mạng mới.

## Ví dụ

**1. Trung tâm hành chính của đơn vị hành chính chứa Quảng Ngãi là gì?** Đáp án: Hà Nội.

- Đơn vị hành chính chứa Quảng Ngãi là gì? → Việt Nam
- Trung tâm hành chính của Việt Nam là gì? → Hà Nội

**2. Đơn vị hành chính chứa Hoàn Kiếm thuộc châu lục nào?** Đáp án: châu Á.

- Đơn vị hành chính chứa Hoàn Kiếm là gì? → Hà Nội
- Hà Nội thuộc châu lục nào? → châu Á

**3. Trung tâm hành chính của đơn vị hành chính chứa Vĩnh Long là gì?** Đáp án: Hà Nội.

- Đơn vị hành chính chứa Vĩnh Long là gì? → Việt Nam
- Trung tâm hành chính của Việt Nam là gì? → Hà Nội

**4. Trung tâm hành chính của đơn vị hành chính chứa Tây Hồ là gì?** Đáp án: Quận Ba Đình.

- Đơn vị hành chính chứa Tây Hồ là gì? → Hà Nội
- Trung tâm hành chính của Hà Nội là gì? → Quận Ba Đình

**5. Đơn vị hành chính chứa Đống Đa thuộc châu lục nào?** Đáp án: châu Á.

- Đơn vị hành chính chứa Đống Đa là gì? → Hà Nội
- Hà Nội thuộc châu lục nào? → châu Á

## Quy tắc và giới hạn

Các template dựa trên P50→P20, P131→P36, P131→P30 và quy tắc ba hop P50→P20→P17 chỉ khi có chuỗi tương ứng. Kiểm tra hướng cạnh, endpoint, conflict ID, shortcut; giới hạn tối đa 3 mỗi pattern, tối đa 20 tổng. Nhãn ngữ nghĩa chỉ là khả dụng cho nghiên cứu, thời gian UNKNOWN và bằng chứng thiếu/mơ hồ vẫn là cảnh báo. Không xác nhận không có mâu thuẫn ngoài dữ liệu; đồ thị không đầy đủ. QADraft độc lập với QASample; phương thức chiếu trả về QASample `pending` cùng bản metadata đầy đủ để không làm mất provenance, không phải xuất gold.

Phân tích và từng lý do ở `docs/phase04b_rejection_analysis.md` và `data/processed/qa_rejection_reasons_04b.json`. Kiểm thử ngoại tuyến: `.\.venv\Scripts\python.exe -m pytest -q`: **57 passed in 2.70s**.
