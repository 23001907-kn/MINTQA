# Phase 05A — Đánh giá chất lượng QA

Đánh giá của trợ lý là phân loại nghiên cứu, không phải quyết định phê duyệt của reviewer thật. Kết quả: **KEEP_DRAFT 0, REVISE 1, REJECT 6**. Tất cả vẫn `DRAFT_UNVERIFIED`, `gold_eligible=false`, `released=false`. REVISE không có nghĩa là đã sẵn sàng dùng hoặc đã xác minh.

Bảy bản ghi trong `data/drafts/mintqa_vi_validated_05a.jsonl` là hồ sơ đánh giá, **không phải bảy QA đã qua duyệt**. Mỗi dòng chứa `draft` theo QADraft, câu gốc `original_question`, `quality_status`, lý do, nguồn kiểm tra thêm và `human_reviewed=false`. Các mẫu REJECT vẫn có mặt để kiểm toán, không đưa vào tập sử dụng. File Phase 04B được giữ nguyên.

## Đánh giá từng câu

Bảng ghi tám ký tự đầu của hash chain; mỗi bản ghi JSONL giữ sample ID, chain ID, fact ID và provenance đầy đủ. Kiểm tra ngoại tuyến xác nhận cả bảy chuỗi khớp fact ID, chiều các cạnh, QID đầu/cuối, object label và đáp án nguồn; kiểm tra này không chứng minh fact đúng. Không có câu hỏi địa lý nào chứng minh được cần hai hop.

| Chain | Câu Phase 04B; đáp án nguồn | Đánh giá | Lý do cụ thể |
|---|---|---|---|
| 081ad4ef | Trung tâm hành chính của đơn vị hành chính chứa Quảng Ngãi là gì? → Hà Nội | REJECT | P131 không quy định cấp duy nhất; Việt Nam là một cấp chứa nhưng câu không chỉ rõ. Có thể đi thẳng từ tỉnh đến thủ đô quốc gia; evidence hop đầu chỉ là khung thông tin, thời gian chưa rõ. |
| 08909e33 | Đơn vị hành chính chứa Hoàn Kiếm thuộc châu lục nào? → châu Á | REJECT | Có thể suy ra châu lục trực tiếp từ Hoàn Kiếm, không cần Hà Nội; lặp mẫu Đống Đa/Cầu Giấy. Evidence là chú thích ảnh và đoạn không chứng minh quan hệ; địa giới cần thời điểm. |
| 09548960 | Trung tâm hành chính của đơn vị hành chính chứa Vĩnh Long là gì? → Hà Nội | REJECT | P131 không chọn duy nhất một cấp; câu mơ hồ, dễ có lối tắt thủ đô, lặp Quảng Ngãi. Evidence hop đầu chỉ là khung thông tin, thời gian chưa rõ. |
| 19f279e4 | Trung tâm hành chính của đơn vị hành chính chứa Tây Hồ là gì? → Quận Ba Đình | REJECT | Cấp chứa không được chỉ rõ; P36 Hà Nội→quận Ba Đình và địa giới theo thời gian cần nguồn trực tiếp. Đoạn được trích chỉ nói lịch sử hình thành Tây Hồ, không chứng minh P36. Không thay đáp án để che vấn đề. |
| 3f137621 | Đơn vị hành chính chứa Đống Đa thuộc châu lục nào? → châu Á | REJECT | Câu hỏi có thể giải trực tiếp từ vị trí Đống Đa, trung gian không cần thiết; lặp cùng mẫu. Evidence là tên ảnh và đoạn không chứng minh quan hệ; địa giới cần thời điểm. |
| 5c3f695e | Đơn vị hành chính chứa Cầu Giấy thuộc châu lục nào? → châu Á | REJECT | Có lối tắt trực tiếp, lặp cùng mẫu. Evidence là thông tin dân tộc và đoạn không chứng minh quan hệ; địa giới cần thời điểm. |
| 7a3fa32d | Tác giả của Truyện Kiều mất ở đâu? → Huế | REVISE | Mẫu tác phẩm→tác giả→nơi mất có phép ghép rõ; câu tự nhiên hơn khi sửa nhẹ. Cần người review chứng cứ, danh tính kinh thành Huế/Q36167, độ duy nhất và khả năng trả lời từ kiến thức có sẵn. Không phụ thuộc phát biểu nơi sinh mâu thuẫn. |

## Câu đã sửa

**Tác giả Truyện Kiều qua đời ở đâu?** Đáp án ứng viên: **Huế**.

Hai câu con vẫn là “Ai là tác giả của Truyện Kiều?” → Nguyễn Du và “Nguyễn Du mất ở đâu?” → Huế. Phép ghép sử dụng cả hai fact nhưng người đã biết tác giả hoặc thông tin tiểu sử có thể trả lời trực tiếp; chưa chứng minh đây là câu hỏi bắt buộc suy luận hai hop đối với mọi người đọc. Không sửa fact hay đáp án để tạo sự phù hợp.

## Quan hệ và nguồn

- [P131](https://www.wikidata.org/wiki/Property:P131) là nằm trong đơn vị hành chính; bản thân tên quan hệ không yêu cầu câu hỏi xác định được cấp bao chứa duy nhất. [P36](https://www.wikidata.org/wiki/Property:P36) là thủ phủ/trung tâm hành chính, không phải quan hệ bao chứa; cần xác minh giá trị và thời điểm. [P30](https://www.wikidata.org/wiki/Property:P30) là châu lục, không chứng minh nút trung gian cần thiết. Chuỗi cùng loại thường có đường tắt địa lý.
- [P50](https://www.wikidata.org/wiki/Property:P50) là tác giả, [P20](https://www.wikidata.org/wiki/Property:P20) là nơi mất. Các fact mẫu Truyện Kiều và Nguyễn Du theo đúng hướng. Wikipedia revision [Truyện Kiều](https://vi.wikipedia.org/wiki/Truy%E1%BB%87n_Ki%E1%BB%81u?oldid=75668390) có trường tác giả; revision [Nguyễn Du](https://vi.wikipedia.org/wiki/Nguy%E1%BB%85n_Du?oldid=75588684) có trường nơi mất Huế. Trạng thái Phase 04B của evidence P20 vẫn là `AMBIGUOUS_EVIDENCE`.
- Kiểm tra thêm [thông cáo Bộ Văn hóa](https://bvhttdl.gov.vn/thong-cao-bao-chi-ky-niem-250-nam-ngay-sinh-dai-thi-hao-nguyen-du-danh-nhan-van-hoa-the-gioi-17652015-7219.htm): trang nêu Nguyễn Du mất tại kinh thành Huế và nêu Truyện Kiều của Nguyễn Du. Bản HTML dự án `data/processed/runs/20261119T165546-03e-29c5c6ac/ministry_source.html`, dòng 731, 737, 761; SHA-256 `426a6ae84e20a6a81107aba01a61a7445a63c2fedc6af9bf6c60bc8a090f60aa`, lấy `2026-11-19T16:55:49.303602+00:00`. Nguồn bổ sung này được lưu như kiểm tra nguồn riêng, không bịa evidence ID hay đổi trạng thái verified.
- Cùng trang Bộ ghi ngày dương lịch 06/09/1820 tại dòng 731 nhưng 16/09/1820 tại dòng 761. Câu QA chỉ hỏi nơi mất, không kết luận ngày nào đúng; cần review độc lập. Nguồn [Cổng Quảng Ninh](https://www.quangninh.gov.vn/bannganh/ttpvhcc/Trang/ChiTietTinTuc.aspx?nid=2109) cũng nêu kinh thành Huế; đã xem trực tuyến, chưa lưu snapshot trong dự án, không giả nhận hash hay tính độc lập của nguồn.

## Giới hạn và kiểm thử

Các địa điểm hành chính có thể thay đổi theo thời gian; không tự áp thời điểm hiện tại lên fact lịch sử. Bằng chứng quan sát được chưa qua review; quan hệ tên giống nhau không tự đồng nhất kinh thành Huế lịch sử với Q36167. Chưa rà soát toàn bộ nguồn ngoài, không chứng minh sự duy nhất hay không tồn tại mâu thuẫn mới. Chỉ có một câu được đề xuất sửa, không có mẫu nào được phê duyệt.

Đã chạy `.\.venv\Scripts\python.exe -m pytest -q`: **57 passed in 1.66s**. Ngoài pytest, đọc và xác thực QADraft, đối chiếu toàn bộ 7 chain, fact, chiều và object ngoại tuyến. Không thay mã, lịch sử review hay dữ liệu gold.