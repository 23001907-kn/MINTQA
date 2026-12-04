# Tiến độ khóa luận MINTQA-VI

| Tuần | Công việc | Sản phẩm nộp GVHD |
|---|---|---|
| 1–2 | Đọc kỹ MINTQA; tải và thống kê lại dữ liệu gốc (mục 4); khảo sát benchmark QA tiếng Việt; chốt danh sách mô hình và cutoff | Related work nháp; bảng mô hình và cutoff; đề xuất T₁ |
| 3–4 | Khảo sát khoảng 1.000 thực thể, popularity và bài bot; đếm fact New và Updated từ từng nguồn | Báo cáo khảo sát để GVHD chốt định nghĩa popularity và kích thước VI-TI / VI-UPD |
| 5–7 | Trích fact, gán nhãn thời gian và popularity; viết template tuyến tính hóa tiếng Việt | Bảng fact có nhãn và thống kê |
| 8–9 | Lấy mẫu chuỗi, sinh và kiểm tra câu hỏi; xuất dữ liệu và kiểm tra định dạng | Dữ liệu v0 và 50 câu mẫu để GVHD xem |
| 10–11 | Người kiểm tra; sửa pipeline; chốt bản v1 | Dữ liệu v1, báo cáo người kiểm tra và thống kê |
| 12–15 | Thí nghiệm RQ1–RQ3: closed-book, RAG trực tiếp, DTR và oracle | Bảng và biểu đồ chính |
| 16–17 | Thực hiện RQ4 trên VI-UPD; kiểm chứng nhãn | Phân tích bổ sung |
| 18 | Tùy chọn: thực hiện RQ5 hoặc RQ6 | Kết quả bổ sung nếu thực hiện |
| 19–20 | Viết khóa luận, phân tích lỗi và chuẩn bị bảo vệ | Bản thảo hoàn chỉnh |

---


# Báo cáo nháp tuần 1–2: MINTQA-VI

**Ngày chuẩn bị:** 30/11/2026  
**Trạng thái:** bản nháp để trao đổi với GVHD; danh sách mô hình và T₁ chưa được phê duyệt. Các kết quả trong bài MINTQA được trích dẫn là kết quả của tác giả, không phải thí nghiệm của khóa luận này.

## 1. Tổng quan nghiên cứu liên quan

### 1.1. Hỏi đáp đa bước và tri thức khó

Hỏi đáp đa bước (multi-hop QA) yêu cầu kết nối nhiều fact để trả lời một câu hỏi. Các benchmark như HotpotQA, MuSiQue và 2WikiMultiHopQA đã tạo nền tảng đánh giá suy luận trên nhiều bằng chứng. MINTQA tập trung thêm vào sự tương tác giữa độ sâu chuỗi suy luận với tri thức phổ biến/ít phổ biến và cũ/mới. Theo bài báo, bộ dữ liệu có 28.366 câu, gồm hai tập POP và TI; mỗi chuỗi được gán nhãn tri thức theo hop. [1]

PopQA nghiên cứu kiến thức về các thực thể ít phổ biến và cho thấy truy hồi có ích đối với nhiều trường hợp mà mô hình khó ghi nhớ. Điều này gợi ý cần khảo sát phổ biến ở cấp fact và phân tích riêng các nhóm phổ biến/ít phổ biến, thay vì chỉ báo cáo một độ chính xác chung. [2]

FreshQA đánh giá kiến thức có thể thay đổi theo thời gian, bao gồm câu hỏi cần tri thức cập nhật và câu hỏi có tiền đề sai. Đây là nghiên cứu quan trọng để đối chiếu VI-UPD: đóng góp của VI-UPD không phải là phát minh ra đánh giá tri thức thay đổi, mà là xây dựng và phân tích dữ liệu tiếng Việt theo hướng đa bước, lưu cặp giá trị cũ/mới và nguồn, tập trung vào bối cảnh Việt Nam. [3]

IRCoT đan xen truy hồi và các bước suy luận, dựa trên ý tưởng truy vấn tiếp theo có thể phụ thuộc vào thông tin vừa tìm được. Phương pháp này liên quan tới câu hỏi so sánh RAG trực tiếp với phân rã và truy hồi theo bước trong MINTQA-VI; DTR của MINTQA và IRCoT có liên hệ nhưng không nên xem là cùng một thuật toán. [4]

### 1.2. Hỏi đáp tiếng Việt

| Bộ dữ liệu | Nhiệm vụ và nguồn | Liên hệ với đề tài |
|---|---|---|
| UIT-ViQuAD | Đọc hiểu tiếng Việt; hơn 23.000 cặp hỏi–đáp do người tạo từ 5.109 đoạn thuộc 174 bài Wikipedia tiếng Việt. [5] | Cơ sở so sánh cho câu hỏi và ngữ cảnh tiếng Việt; mục tiêu chính là đọc hiểu, không phải phân tầng fact theo popularity và thời gian như thiết kế đề xuất. |
| UIT-ViQuAD 2.0 | Mở rộng bài toán đọc hiểu, bao gồm cả câu hỏi không có đáp án trong ngữ cảnh. [6] | Gợi ý kiểm tra tính có thể trả lời và tính đầy đủ của ngữ cảnh. |
| VIMQA | Benchmark QA đa bước tiếng Việt thu thập từ Wikipedia bằng cộng đồng, kèm supporting facts. [7] | Đối chứng trực tiếp và quan trọng: QA đa bước tiếng Việt đã tồn tại. Cần so sánh cụ thể về nguồn, cách gán nhãn và loại câu hỏi; không tuyên bố MINTQA-VI là benchmark đa bước tiếng Việt đầu tiên. |
| ViMMRC 2.0 | Đọc hiểu trắc nghiệm tiếng Việt trên văn bản văn học. [8] | Bổ sung góc nhìn về QA trắc nghiệm và miền văn học, khác thiết kế câu trả lời factoid đang đề xuất. |

**Khoảng trống nghiên cứu được đề xuất, chưa phải khẳng định tuyệt đối:** khảo sát các công trình trên cho thấy có cơ sở để nghiên cứu một benchmark kết hợp câu hỏi đa bước tiếng Việt với phân tích popularity theo bối cảnh Việt Nam và các fact thay đổi có cặp giá trị cũ/mới, nguồn và thời điểm. Cần tiếp tục rà soát tài liệu để xác định mức độ mới thực sự, đặc biệt đối chiếu VIMQA, các benchmark temporal QA và các nghiên cứu công bố gần đây.

## 2. Bảng mô hình và cutoff dự kiến

Cutoff ở đây là thông tin được nhà phát triển công bố về độ mới của dữ liệu; ngày phát hành hoặc cập nhật trang không thay thế được cutoff. Ngày truy cập các nguồn dưới đây: 30/11/2026. Danh sách là **đề xuất**, chưa phải cam kết chạy và chưa xác nhận tài nguyên.

| Mô hình và phiên bản dự kiến | Vai trò | Loại / cỡ | Cutoff xác minh được | Nguồn và lưu ý |
|---|---|---|---|---|
| Qwen2.5-7B-Instruct | Đa ngữ, cỡ nhỏ trong cặp cùng họ | Trọng số mở, ~7B | **Chưa xác minh được trong model card** | [Model card](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct); không suy ra cutoff từ ngày phát hành. |
| Qwen2.5-14B-Instruct | So sánh kích thước cùng họ | Trọng số mở, ~14B | **Chưa xác minh được trong model card** | [Model card](https://huggingface.co/Qwen/Qwen2.5-14B-Instruct); cần tìm thêm tài liệu của nhà phát triển. |
| Llama-3.1-8B-Instruct | Đa ngữ, khác họ | Trọng số mở, ~8B | **12/2023 cho dữ liệu tiền huấn luyện** | [Model card Meta](https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct). Mốc tiền huấn luyện không đảm bảo bao quát toàn bộ dữ liệu hậu huấn luyện. Kiểm tra điều kiện cấp phép/truy cập. |
| Vistral-7B-Chat | Mô hình hướng tiếng Việt | Trọng số mở, ~7B | **Chưa xác minh được** | [Model card](https://huggingface.co/Viet-Mistral/Vistral-7B-Chat); cần kiểm tra dữ liệu và giấy phép. |
| Mô hình đóng qua API | Đối chứng tùy chọn; closed-book và RAG trực tiếp | Đóng, phiên bản cụ thể chưa chọn | **Chưa xác định** | Chọn sau theo ngân sách, khả năng truy cập, phiên bản và tài liệu chính thức; báo cáo riêng. |

**Khuyến nghị:** bốn mô hình đầu là danh sách ứng viên, trong đó chỉ Llama có cutoff tiền huấn luyện đã kiểm tra được trong nguồn ở trên. Không thể khẳng định nhóm mở đáp ứng điều kiện T₁ khi cutoff của ba mô hình còn lại chưa rõ. Cần tìm bằng chứng bổ sung hoặc phân tích các mô hình không rõ cutoff như nhóm có độ bất định riêng. Không sử dụng ngày phát hành như bằng chứng chắc chắn rằng toàn bộ dữ liệu huấn luyện dừng trước ngày đó.

**Tài nguyên:** máy hiện được nhận diện là Intel HD Graphics 520; chưa có GPU NVIDIA được xác nhận. Các thí nghiệm 7B–14B, đặc biệt DTR và dense retrieval trên toàn bộ benchmark, cần kiểm tra RAM, thời gian chạy và phương án GPU/thuê máy. Thư viện đã cài không đồng nghĩa trọng số mô hình đã có hoặc chạy được ở quy mô đề tài.

## 3. Đề xuất T₁ và T₂

**Đề xuất làm việc: T₁ = 2024-12-31 23:59:59 theo giờ Việt Nam (UTC+07:00), tương đương 2024-12-31 16:59:59 UTC.** Một cách triển khai an toàn hơn là dùng ranh giới loại trừ `2024-12-31T17:00:00Z`: Old tại thời điểm ngay trước ranh giới; New có thời điểm sự kiện từ ranh giới này trở đi. Trường hợp nguồn chỉ có ngày, ghi rõ độ chính xác ngày và xử lý các trường hợp ở ranh giới nhất quán.

Mốc này cho phép khảo sát nhiều thay đổi năm 2025. Nghị quyết 202/2025/QH15 có hiệu lực ngày 12/06/2025; chính quyền các tỉnh, thành phố hình thành sau sắp xếp được quy định hoạt động từ 01/07/2025. Phải xác định ngày thích hợp cho từng fact, không mặc định mọi thay đổi có cùng ngày. [9]

**T₂ chưa chốt:** khi bắt đầu thu thập chính thức, chọn một mốc cố định sau T₁, ghi múi giờ, bản dump/revision, ngày truy xuất và nguồn. Cần kiểm tra khả năng dựng lại trạng thái Wikidata tại T₁, lịch sử viwiki và số lượng fact có thể xác minh.

Điều kiện theo định hướng là T₁ không sớm hơn cutoff muộn nhất của nhóm mở chính. Vì cutoff của nhiều ứng viên chưa được xác minh, T₁ này **chưa đáp ứng điều kiện để kết luận đã chốt**. Nếu chọn mô hình có cutoff sau T₁, phân tích riêng mô hình đó; nếu cần bảo đảm điều kiện cho tất cả mô hình chính, điều chỉnh T₁ hoặc chọn lại nhóm mô hình. So sánh hai snapshot chỉ cho biết fact có trong KG hay không; nhãn New còn cần bằng chứng sự kiện thực sự xảy ra sau T₁. Cần cân nhắc rủi ro rò rỉ dữ liệu và hậu huấn luyện ngay cả khi cutoff đã biết.

**Cần GVHD quyết định:** (1) chấp thuận danh sách ứng viên hay thay mô hình; (2) có giữ T₁ khi một số cutoff chưa công bố hay không; (3) tài nguyên chạy và phạm vi mô hình đóng; (4) thời điểm chốt T₂ sau khảo sát.

## 4. Tóm tắt chi tiết MINTQA gốc

### 4.1. Bài toán và đóng góp

He và cộng sự xây dựng MINTQA để đo khả năng trả lời câu hỏi 1–4 hop khi các bước suy luận chứa tri thức phổ biến hoặc ít phổ biến, cũ hoặc mới. Điểm chính là nhãn ở **từng hop**, nên có thể phân tích chuỗi hỗn hợp chứ không chỉ gán một nhãn cho cả câu hỏi. Hai tập là POP (popularity) và TI (temporal information), tổng 28.366 câu tiếng Anh. [1]

Ví dụ minh họa: “Thủ đô của quốc gia nơi tỉnh X tọa lạc nằm cạnh con sông nào?” cần tìm quốc gia của X → thủ đô quốc gia → con sông cạnh thủ đô. Mỗi mũi tên tương ứng một fact; sai một hop có thể làm sai đáp án cuối. Đây là ví dụ giải thích cấu trúc, không phải bản dịch để đưa vào MINTQA-VI.

### 4.2. Dữ liệu và nhãn

| Tập | 1 hop | 2 hop | 3 hop | 4 hop | Tổng | Quan hệ |
|---|---:|---:|---:|---:|---:|---:|
| POP | 5.894 | 4.428 | 4.664 | 2.901 | 17.887 | 140 |
| TI | 3.949 | 2.198 | 2.057 | 2.275 | 10.479 | 189 |

Số lượng đã được kiểm tra sơ bộ trên hai file JSONL đã clone và khớp Table 2. Theo dữ liệu gốc, `type` dùng F/R cho POP, N/O cho TI; con số nhãn đếm trên hop, không phải số câu. Repository có `triple`, `question`, `type`, `answer`, `facts` và, với câu đa bước, `subquestion`/`subanswer`. Tập Hugging Face thêm `num_hops`. [1, 10, 11]

### 4.3. Cách xây dựng

1. **Thu thập fact:** POP dựa trên fact rút trích từ Wikipedia, liên kết với Wikidata; tác giả đo popularity theo tần suất xuất hiện triple rút trích trong corpus Wikipedia. Đây không đồng nhất với định nghĩa đồng xuất hiện hai tên trong một câu mà MINTQA-VI đề xuất. [1, mục 3.1]
2. **Gán nhãn thời gian:** TI so sánh trạng thái Wikidata 2021 và 2024 để phân biệt fact cũ/mới theo định nghĩa bài gốc. Fact mới trong KG không nhất thiết là sự kiện mới trong thế giới; MINTQA-VI cần thêm kiểm chứng thời điểm sự kiện.
3. **Lấy mẫu chuỗi:** chọn chuỗi fact liên thông theo các ràng buộc nhằm hạn chế vòng, đường tắt và mơ hồ; các chuỗi chứa phối hợp nhãn ở từng bước.
4. **Sinh câu hỏi:** dùng LLM sinh câu hỏi chính và câu hỏi con dựa trên chuỗi, sau đó kiểm tra chất lượng. Tác giả cung cấp fact liên quan để phục vụ đánh giá có truy hồi.

Cần phân biệt phương pháp mô tả trong bài với chính dữ liệu phát hành: các file JSONL gốc biểu diễn triple bằng nhãn, không cung cấp QID/PID như khóa trong từng bản ghi. Vì vậy không nên suy ra có thể tái lập định danh của mọi fact chỉ từ tên.

### 4.4. Thiết lập đánh giá và cách đọc kết quả

Tác giả đánh giá 22 LLM với temperature 0. Các hướng chính là: trả lời bằng kiến thức tham số; truy hồi trực tiếp bằng câu hỏi chính; phân rã rồi truy hồi từng bước (DTR); và phân rã với quyết định truy hồi động (DDR). DTR sinh câu hỏi con, truy hồi năm đoạn mỗi bước và dừng khi có đáp án hoặc đạt tối đa năm vòng. BM25, Contriever và Promptpriever được so sánh; oracle/gold dùng thông tin chuẩn để khảo sát giới hạn khi bớt lỗi truy hồi hoặc phân rã. [1, mục 4–7]

Độ đo gốc xem dự đoán là đúng khi đáp án chuẩn xuất hiện trong câu trả lời sau chuyển chữ thường. Cách này có thể chấp nhận một số câu sai chứa đáp án, bỏ sót biến thể tên và không tự kiểm chứng lập luận; MINTQA-VI cần chuẩn hóa tiếng Việt, aliases và kiểm tra bổ sung. Oracle là điều kiện lý tưởng để phân tích lỗi, không phải kết quả của hệ thống triển khai thực tế.

### 4.5. Phát hiện và ý nghĩa

- Tác giả thấy hiệu năng giảm khi số hop tăng và dữ liệu TI khó hơn POP trong nhiều thiết lập. Ví dụ GPT-4o đạt 77,79% trên POP 1-hop so với 21,17% trên TI 1-hop theo bài báo. Hai tập khác nhau về dữ liệu và phân bố, nên không thể quy toàn bộ chênh lệch cho độ mới. [1, mục 5]
- Truy hồi có thể giúp, nhưng còn phụ thuộc bộ truy hồi, dữ liệu và mô hình; truy hồi sai hoặc dư thông tin có thể đưa nhiễu.
- Trên POP, tác giả báo cáo mô hình lớn hơn 14B thường hưởng lợi từ phân rã và truy hồi so với truy hồi trực tiếp, trong khi nhóm dưới 8B có thể kém hơn do lỗi phân rã. Trên TI, truy hồi trực tiếp tốt hơn DTR với phần lớn mô hình trong thí nghiệm. Đây là kết quả theo thiết lập bài gốc, không bảo đảm đúng với tiếng Việt. [1, mục 7.1]
- Thông tin vàng thường cải thiện kết quả nhưng không xóa hết lỗi, cho thấy cần tách lỗi truy hồi, phân rã và tổng hợp; mô hình vẫn có thể tổng hợp sai ngay khi được cung cấp bằng chứng.
- Mẫu nhãn hỗn hợp có thể khó trong một số phân tích; cần xem phân bố và số mẫu từng ô trước khi khái quát, vì bài gốc không có mọi tổ hợp nhãn.

### 4.6. Giới hạn và bài học cho MINTQA-VI

MINTQA gốc dùng dữ liệu tiếng Anh và định nghĩa nhãn dựa trên nguồn và các snapshot của tác giả. Nó không trực tiếp đo độ phổ biến trong cộng đồng tiếng Việt, cũng không thiết kế một tập VI-UPD gồm cặp giá trị cũ/mới được xác minh như đề xuất. Nhãn New của MINTQA dựa vào trạng thái KG, nên không tự chứng minh sự kiện mới xảy ra sau cutoff. Tên thực thể có thể gây nhập nhằng; cần QID, statement ID, nguồn và ngày cho bản tiếng Việt. Không nên coi số lượng mẫu lớn là bằng chứng mọi câu đúng hoặc tự nhiên: cần kiểm tra người chấm, đánh giá độ đồng thuận và báo cáo tỷ lệ lỗi.

Repository [10] hiện công bố hai tập dữ liệu và README; README nêu mã dự án đầy đủ đang được sắp xếp để công bố. Vì vậy việc tái lập toàn bộ quy trình và kết quả không nên được xem là đã hoàn tất. Các kết quả trên là tóm tắt bài báo và số lượng đọc sơ bộ từ file, chưa phải kết quả chạy LLM của nhóm.

## Tài liệu tham khảo

1. He et al. (2026), *MINTQA*, ACL 2026: https://aclanthology.org/2026.acl-long.18/
2. Mallen et al. (2023), *When Not to Trust Language Models* (PopQA): https://aclanthology.org/2023.acl-long.546/
3. Vu et al. (2024), *FreshLLMs / FreshQA*: https://aclanthology.org/2024.findings-acl.813/
4. Trivedi et al. (2023), *IRCoT*: https://aclanthology.org/2023.acl-long.557/
5. Nguyen et al. (2020), *UIT-ViQuAD*: https://aclanthology.org/2020.coling-main.233/
6. *VLSP 2021 – ViMRC Challenge*: https://arxiv.org/abs/2203.11400
7. Le et al. (2022), *VIMQA*: https://aclanthology.org/2022.lrec-1.700/
8. Luu et al. (2025), *ViMMRC 2.0*: https://huggingface.co/datasets/uitnlp/vimmrc2.0
9. Nghị quyết 202/2025/QH15: https://vanban.chinhphu.vn/?pageid=27160&docid=213930
10. Repository MINTQA: https://github.com/probe2/multi-hop
11. Dataset card MINTQA: https://huggingface.co/datasets/probejie/MINTQA


---

# Cập nhật tuần 3–4

**T₁ đã chốt:** hết ngày 31/12/2024 giờ Việt Nam (ranh giới loại trừ 2024-12-31T17:00:00Z). T₂ chưa chốt.

**Trạng thái: chưa hoàn thành.** Cấu hình chỉ có 6 thực thể hạt giống; chưa khảo sát 1.000 thực thể, chưa đo popularity, tương quan, tỷ lệ bài bot hay đếm fact New và Updated đủ bằng chứng. Pilot nguồn có 2 tài liệu, 2 ứng viên và 0 fact đã được người phê duyệt (data/processed/source_coverage_03e.json). API viwiki phản hồi HTTP 200 khi kiểm tra kết nối.

Nguồn sắp xếp cấp xã năm 2025: https://xaydungchinhsach.chinhphu.vn/danh-sach-3321-don-vi-hanh-chinh-cap-xa-tai-34-tinh-thanh-sau-sap-xep-sap-nhap-119250710102358656.htm . Số 3.321 đơn vị hành chính không tương đương số fact Updated hợp lệ. Đơn vị mới không mặc nhiên cùng định danh với đơn vị cũ.

Cần lấy mẫu và thu thập chỉ số; đo tương quan, bài bot; đếm và xác minh fact theo nguồn, đánh giá chain và đề xuất quy mô VI-TI/VI-UPD. Chưa thể xác nhận hoàn thành tuần 3–4.


## Kết quả khảo sát bổ sung ngày 03/12/2026

Đã thu thập mẫu ngẫu nhiên 1.000 trang viwiki hiện có; 974 có QID, không là trang định hướng và có revision đầu trước T₁. Có 938 trang đủ 12 tháng pageviews 2024, 995 trang có số sitelinks hiện tại. Trên 936 trang đủ điều kiện ghép hai chỉ số và tạo trước T₁, Spearman ρ = 0,5283. Đây là phân tích thăm dò, chưa phân tầng và sitelinks không phải số đo tại T₁.

Trong nhóm 974 trang, 6 người tạo thuộc nhóm bot hiện tại; một trang trong số đó có độ dài hiện tại dưới 1.000 byte. Cách đo chỉ là proxy, không xác nhận trạng thái bot hoặc độ dài bài lúc tạo. Danh sách mẫu và số liệu ở data/week34/, phương pháp và giới hạn ở docs/bao_cao_tuan_3-4.md; câu hỏi GVHD ở README_CAU_HOI_TUAN_3-4.md. Khảo sát nguồn sơ bộ có 3 ứng viên Updated nhân sự và 1 ứng viên New, chưa xác nhận đủ điều kiện, tại docs/week34_sources.md.

**Chưa hoàn thành tuần 3–4:** còn thiếu fact_pop theo corpus, inlinks, pageviews toàn cầu, phân tầng loại thực thể, xác minh ước lượng bài bot và đếm fact đủ chuẩn theo từng nguồn sau khi chốt T₂. Không dùng số ứng viên làm số fact đã xác minh.


## Điều chỉnh phạm vi mẫu theo yêu cầu

Ngày 03/12/2026, người thực hiện yêu cầu chọn thực thể gắn với Việt Nam. Đã tuyển 1.000 ứng viên có bài viwiki theo quan hệ Wikidata: 233 người có quốc tịch Việt Nam, 233 địa điểm ở Việt Nam, 233 tổ chức ở Việt Nam, 232 tác phẩm có xuất xứ Việt Nam và 69 sự kiện gắn với Việt Nam. Danh sách, điều kiện chi tiết và giới hạn tại `data/week34_vietnam/sample_1000.csv` và `data/week34_vietnam/README.md`.

Đây là mẫu ứng viên theo thông tin Wikidata hiện tại, chưa xác minh thủ công hoặc kiểm tra tồn tại trước T₁; truy vấn giới hạn không đại diện ngẫu nhiên toàn bộ thực thể Việt Nam. Các chỉ số từ mẫu cũ 1.000 trang ngẫu nhiên **không áp dụng cho mẫu mới**. Tuần 3–4 vẫn chưa hoàn thành: cần kiểm tra T₁, đo popularity, tương quan, bài bot và fact New/Updated đủ bằng chứng theo nguồn.


## Popularity trên mẫu gắn Việt Nam — 03/12/2026

Đã thu thập popularity cho 1.000 thực thể ứng viên: 875 đủ 12 tháng viwiki 2024; 463 đủ 12 tháng enwiki 2024; 1.000 có sitelinks Wikidata hiện tại và 1.000 có số trang liên kết vào viwiki hiện tại. Mẫu, kết quả và giới hạn ở `data/week34_vietnam/popularity_1000.csv` và `data/week34_vietnam/BAO_CAO_POPULARITY.md`. Mốc thời gian không đồng nhất: sitelinks và inlinks là hiện tại, chưa phải snapshot T₁; chưa gộp tên cũ, redirect trong pageviews.

Đã chọn 1.000 fact ứng viên hiện tại từ Wikidata và tải dump viwiki 01/11/2026 để tính fact_pop; fact còn chưa được xác minh và tập quan hệ bị lệch về P17, P27, P495. Phép quét corpus và báo cáo fact_pop chưa hoàn thành tại thời điểm cập nhật; số thiếu không phải 0. Do đó chưa thể xác nhận đã tính đủ toàn bộ chỉ số hay hoàn thành tuần 3–4.
