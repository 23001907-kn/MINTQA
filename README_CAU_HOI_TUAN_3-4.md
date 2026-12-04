# Tuần 3–4: Kết quả khảo sát và câu hỏi cho giáo viên

Hai mốc đang dùng tạm thời: **T₁ hết ngày 31/12/2024, T₂ hết ngày 31/12/2025**, theo giờ Việt Nam. Kết quả khảo sát còn sơ bộ.

## (a) 1.000 thực thể, popularity, tương quan và bài bot

### Đã làm được

- Chọn **1.000 ứng viên gắn với Việt Nam**. Kiểm tra tự động Wikidata tại T₁: 815 đáp ứng điều kiện máy kiểm tra; 111 thiếu ít nhất một điều kiện; 74 không tìm thấy revision trước T₁. Chưa xác nhận thủ công.
- Thu thập đủ 12 tháng lượt xem năm 2024 cho **875 trang tiếng Việt** và **463 trang tiếng Anh**; sitelinks và inlinks hiện tại cho 1.000 ứng viên. Đã dựng lại **sitelinks tại T₁ cho 926 ứng viên**, 74 trường hợp còn trống.
- Tính **fact_pop cho 1.000 fact ứng viên** bằng số câu đồng xuất hiện chủ thể và đối tượng trong bản Wikipedia tiếng Việt 01/11/2026. Đây là xấp xỉ; từng fact chưa được kiểm chứng độc lập.
- Đối chiếu từng fact với revision Wikidata tại T₁: **867/1.000** có cùng chủ thể, thuộc tính và đối tượng được ghi; **59** không được ghi; **74** không đối chiếu được. Trong 867, có **810** đồng thời thuộc nhóm 815 thực thể đáp ứng điều kiện máy kiểm tra. Đây là kiểm tra dữ liệu Wikidata, không chứng minh fact đúng ngoài thực tế.
- Đo tương quan Spearman: sitelinks T₁ và lượt xem tiếng Việt là **0,4750** (870 cặp); sitelinks T₁ và fact_pop là **0,4021** (926 cặp). Cặp sau vẫn lệch mốc do fact_pop từ năm 2026. Trên tập 810 fact vừa có trong Wikidata T₁ vừa thuộc nhóm thực thể đạt kiểm tra tự động, fact_pop và sitelinks T₁ có Spearman **0,4140** (810 cặp), fact_pop và lượt xem tiếng Việt có **0,6790** (766 cặp); vẫn là kết quả thăm dò do dữ liệu khác mốc.
- Khảo sát phân tầng **200 trang**: 5 trang do tài khoản có quyền bot cục bộ lúc tạo, 150 không có bằng chứng quyền bot cục bộ, 45 chưa phân loại. Tỷ lệ có trọng số trong mẫu 1.000 là **2,9125%**; phần chưa phân loại có trọng số **22,515%**. Năm trang phát hiện đều trên 1.000 byte mã wiki tại T₁.

### Còn thiếu để đáp ứng đầy đủ

1. Kiểm chứng thủ công danh tính, mối liên hệ Việt Nam tại T₁; xử lý 111 trường hợp thiếu tiêu chí và 74 trường hợp không có revision. Không tìm thấy revision không chứng minh thực thể chưa tồn tại.
2. Đối chiếu tiêu đề cũ, xử lý lượt xem thiếu; phân biệt không có bài và dữ liệu chưa thu thập.
3. Thống nhất với cô mốc thời gian các chỉ số: **inlinks vẫn là số hiện tại, fact_pop dùng bản năm 2026**. Nếu bắt buộc tại T₁ thì tái dựng hoặc tính lại; kiểm tra tính đúng của fact_pop và fact ứng viên.
4. Tính lại tương quan sau khi hoàn thiện dữ liệu và thống nhất mẫu/mốc; ghi số cặp hợp lệ và cách xử lý dữ liệu thiếu.
5. Kiểm tra 45 trang chưa phân loại, bot toàn cục và lịch sử; thống nhất định nghĩa bài bot/bài sơ khai, ngưỡng và thời điểm đo, rồi tính lại tỷ lệ và khoảng tin cậy phù hợp. Byte wikitext không tự chứng minh bài sơ khai.

## (b) Đếm fact New và Updated theo từng nguồn mục 6.2

### Đã làm được

- Trong phạm vi đã xem có **9 ứng viên New** và **5 trường hợp Updated có bằng chứng trước/sau**; chưa khẳng định cả 14 đạt chuẩn benchmark.
- Theo nhóm nguồn: hành chính **2 New ứng viên, 3 Updated có bằng chứng**; nhân sự **0 New, 2 Updated có bằng chứng**; thực thể mới **1 New ứng viên**. Ngoài ra có **6 ứng viên New từ các thực thể Wikidata chưa có revision T₁**; chưa cộng chồng vào từng nhóm nguồn trước khi chốt cách phân loại. Đây không phải tổng fact của từng nguồn.
- So sánh 24 quan hệ Wikidata cho **926 thực thể có revision ở cả hai mốc**, tìm được **83 giá trị mới xuất hiện**. Trong 82 giá trị thiếu ngày đủ rõ theo bộ lọc, đã kiểm chứng **13 quan hệ thuộc KG-new**, gồm 9 quan hệ có nguồn độc lập trước T₁ và 4 quan hệ có bằng chứng từ phiên bản Wikipedia trước T₁ được đối chiếu thêm nguồn; còn **69** chưa được kiểm chứng theo cách này. Một giá trị khác có ngày năm 1999 là ứng viên KG-new riêng. 74 thực thể thiếu revision T₁ không nằm trong phép so sánh.
- Đã lưu ví dụ, nguồn và revision trong phần chi tiết bên dưới và thư mục data/week34_vietnam/.

### Còn thiếu để đáp ứng đầy đủ

1. Quy định phạm vi khảo sát và đơn vị đếm cho từng nguồn; tiếp tục trích và đếm để có bảng New/Updated theo nguồn, tổng số đã kiểm và tỷ lệ loại minh bạch.
2. Với mỗi New, chứng minh statement không có tại T₁ **và** sự kiện xảy ra sau T₁, không muộn hơn T₂. Kiểm chứng 9 ứng viên hiện có, trong đó 6 fact phát hành/bắt đầu năm 2025, và rà 69 giá trị Wikidata chưa rõ bằng nguồn ngoài.
3. Với mỗi Updated, xác minh cùng chủ thể và quan hệ, giá trị cũ/mới tại hai mốc, ngày hiệu lực và định danh. Làm rõ xã cũ/mới cùng tên, cấp trên trực tiếp, quan hệ nhiều đối tượng và chức danh quyền bộ trưởng.
4. Bổ sung QID, statement ID hoặc định danh được chấp nhận, revision hai mốc, URL, đoạn trích, ngày truy cập, ngày hiệu lực và nguồn gán nhãn; đối chiếu độc lập và khử trùng lặp.
5. Sau kiểm chứng, cập nhật số **đạt tiêu chí**, số bị loại và lý do theo từng nguồn. Chưa xác định số fact đạt chuẩn cuối cùng; không coi trường hợp chưa kiểm tra là 0.

## Những điểm quan trọng cần giáo viên chốt

1. **Định nghĩa popularity:** chọn chỉ số chính và cách phân chia phổ biến/ít phổ biến; có bắt buộc mọi chỉ số được dựng tại T₁ không? Đề xuất dùng fact_pop cùng lượt xem viwiki để đối chiếu và ghi rõ thiếu dữ liệu, lệch mốc.
2. **Quy mô bộ dữ liệu:** kích thước mục tiêu và tối thiểu của VI-TI và VI-UPD nên là bao nhiêu, sau khi xét khả năng thu thập fact đủ bằng chứng?


---

# Khảo sát phần (b): fact New và Updated theo nguồn 6.2

Ngày khảo sát: 03/12/2026. Hai mốc tạm chốt: T₁ hết ngày 31/12/2024 và T₂ hết ngày 31/12/2025, múi giờ Việt Nam (tương ứng ngưỡng loại trừ 17:00 UTC của ngày tương ứng).

## Kết quả khảo sát hữu hạn

Đơn vị đếm ở bảng này là một quan hệ (chủ thể, thuộc tính, giá trị), hoặc một so sánh giá trị cũ/mới của cùng chủ thể và quan hệ. Đây không phải tổng số fact toàn bộ nguồn. Chưa có kiểm tra độc lập, đối chiếu đầy đủ QID/statement và cách biểu diễn quan hệ nên chưa chốt số fact đạt chuẩn benchmark.

| Nhóm nguồn | Đã xác định từ bằng chứng nguồn | New ứng viên cần xác minh statement T₁ | Updated có bằng chứng cũ/mới | Lưu ý |
|---|---|---:|---:|---|
| Sắp xếp hành chính | 2 trường hợp hình thành đơn vị mới; 3 xã giữ nguyên có thay đổi cấp trên trực tiếp | 2 | 3 | Đơn vị mới và cũ cùng tên cần quy tắc định danh; cấp hành chính chuyển từ 3 cấp sang 2 cấp. |
| Thay đổi nhân sự | 2 bộ có thay đổi bộ trưởng chính thức | 0 | 2 | Tính Bộ Ngoại giao và Bộ Nội vụ; đối chiếu QID và tính liên tục của quan hệ. |
| Thực thể mới | 1 trường được phép thành lập | 1 | 0 | Cần xác minh statement không có tại T₁, định danh, viwiki và diễn giải ngày. |
| Wikidata, 24 quan hệ chọn trước, 1.000 ứng viên | 926 thực thể có bản so sánh T₁/T₂; 83 giá trị xuất hiện mới ở T₂ | 0 xác nhận, 82 thiếu ngày / độ chính xác | Chưa xác minh | 1 giá trị có ngày trước T₁, ứng viên KG-new. Không kết luận không có New; cần kiểm tra nguồn ngoài, 74 thực thể thiếu bản T₁. |

Cộng trong phạm vi nguồn văn bản đã xem: **3 ứng viên New, 5 trường hợp Updated có bằng chứng nguồn trước/sau**. Cả 8 vẫn cần hoàn thiện theo tiêu chí benchmark. Không cộng 83 chênh lệch Wikidata vào tổng này: có thể trùng nguồn và chưa xác minh ngữ nghĩa/ngày. Có thể mở rộng khảo sát sang các nguồn và quan hệ khác.

## Nhân sự: 2 Updated theo nguồn chính thức

Mỗi trường hợp là bộ → người giữ chức bộ trưởng chính thức, một giá trị tại mỗi mốc. Nguồn: label_source = official_doc; ngày truy cập 03/12/2026.

1. **Bộ Ngoại giao:** Bùi Thanh Sơn → Lê Hoài Trung. [Nguồn chức vụ cũ](https://xaydungchinhsach.chinhphu.vn/tom-tat-tieu-su-dong-chi-bui-thanh-son-119240812115729558.htm) ghi ông Sơn tiếp tục làm Bộ trưởng năm 2024; [phê chuẩn 25/10/2025](https://xaydungchinhsach.chinhphu.vn/quoc-hoi-phe-chuan-bo-nhiem-3-bo-truong-119251025120404935.htm) ghi ông Trung làm Bộ trưởng; [danh sách Chính phủ](https://chinhphu.vn/thanh-vien-chinh-phu-qua-cac-thoi-ky-68352?governId=3614) nêu ngày chuyển. Trước đó ông Trung được giao quyền ngày 29/08/2025. Tách quyền và chính thức.
2. **Bộ Nội vụ:** Phạm Thị Thanh Trà → Đỗ Thanh Bình. [Bài tháng 12/2024](https://xaydungchinhsach.chinhphu.vn/co-ban-hoan-thanh-cac-de-an-sap-xep-tinh-gon-bo-may-tham-muu-thuc-hien-4-6-nhiem-vu-cai-cach-tien-luong-119241221120407603.htm), [danh sách Chính phủ](https://chinhphu.vn/thanh-vien-chinh-phu-qua-cac-thoi-ky-68352?governId=3614) và [phê chuẩn 25/10/2025](https://xaydungchinhsach.chinhphu.vn/quoc-hoi-phe-chuan-bo-nhiem-3-bo-truong-119251025120404935.htm). Ông Nguyễn Tiến Hải chỉ làm bộ trưởng trong năm 2026 nên không dùng cho T₂.

Bộ Công Thương: ông Lê Mạnh Hùng là **quyền** Bộ trưởng từ 20/12/2025 theo [Quyết định 2768/QĐ-TTg](https://xaydungchinhsach.chinhphu.vn/thu-tuong-giao-ong-le-manh-hung-giu-chuc-bo-truong-bo-cong-thuong-119251222113256383.htm). Không cộng vào 2 thay đổi bộ trưởng chính thức ở trên; nếu quy ước quan hệ là người điều hành bộ bao gồm quyền bộ trưởng, đây là một ứng viên Updated bổ sung.

Kiểm tra Wikidata Q6867039: bản T₁ revision 2253941433, ngày 28/09/2024, không có P488; bản T₂ revision 2382326905, ngày 21/07/2025, ghi P488 = Q30921853 (Bùi Thanh Sơn). Bản T₂ chưa phản ánh bổ nhiệm ngày 25/10/2025; nguồn chính thức bổ sung thay vì coi bản này là chân lý. Liên kết revision: https://www.wikidata.org/w/index.php?title=Q6867039&oldid=2253941433 và https://www.wikidata.org/w/index.php?title=Q6867039&oldid=2382326905.

## Hành chính: 3 Updated có bằng chứng và 2 New ứng viên

Quy ước tạm: quan hệ là **đơn vị hành chính cấp trên trực tiếp**, không phải tỉnh bao chứa theo quan hệ bắc cầu. Các xã dưới đây được nghị quyết nêu là không thực hiện sắp xếp; cần kiểm tra QID và tính liên tục trước khi đưa vào benchmark.

- **Xã Hòn Nghệ:** huyện Kiên Lương → tỉnh An Giang. [Công an An Giang, hoạt động năm 2024](https://tracuu-congan.angiang.gov.vn/Trang/TinTuc/ChiTiet.aspx?chuyenmuc=142&nid=6440); [Nghị quyết 1654, trang 7](https://moha.gov.vn/Upload/KND/vb/vbqp/Lists/VBQP/Attachments/461/772025152729An%20Giang_0001.pdf#page=7).
- **Xã Sơn Hải:** huyện Kiên Lương → tỉnh An Giang. [Nguồn năm 2024](https://tracuu-congan.angiang.gov.vn/Trang/TinTuc/ChiTiet.aspx?chuyenmuc=142&nid=6440); cùng nghị quyết trên.
- **Xã Bình Giang:** huyện Hòn Đất → tỉnh An Giang. [Nguồn về xã Bình Giang, huyện Hòn Đất năm 2024](https://baodauthau.vn/ngay-18102024-dau-gia-quyen-su-dung-dat-tai-huyen-hon-dat-tinh-kien-giang-post166315.html); cùng nghị quyết trên.

Nghị quyết liệt kê 3 xã thuộc tỉnh An Giang sau sắp xếp, nêu các xã không thực hiện sắp xếp và thời điểm vận hành chính quyền địa phương 01/07/2025. Đối chiếu lại quy tắc cấp trên trực tiếp và định danh Wikidata; không suy luận ba xã bị sáp nhập.

- **New HC01:** thành phố Cần Thơ mới → hình thành từ Cần Thơ cũ, Sóc Trăng và Hậu Giang, theo [Nghị quyết 202/2025/QH15 khoản 19 Điều 1](https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/6/202qh.signed.pdf#page=4), thông qua 12/06/2025, chính quyền mới hoạt động 01/07/2025.
- **New HC02:** xã Hy Cương mới → hình thành từ Thanh Đình, Chu Hóa và Hy Cương cũ, theo [Nghị quyết 1676/NQ-UBTVQH15 khoản 1 Điều 1](https://xaydungchinhsach.chinhphu.vn/toan-van-nghi-quyet-so-1676-nq-ubtvqh15-sap-xep-cac-dvhc-cap-xa-cua-tinh-phu-tho-nam-2025-119250616204317326.htm), thông qua 16/06/2025, chính quyền mới hoạt động 01/07/2025.

Mỗi hàng New trên tạm tính một quan hệ tổng hợp; nếu tách thành ba quan hệ nhị phân thì số đếm khác. Chưa kiểm tra statement vắng tại T₁, QID hoặc quy tắc cùng tên; chưa chốt nhãn.

## Thực thể mới: 1 New ứng viên

Trường Đại học Tâm Anh → ngày được phép thành lập 30/12/2025, theo [Quyết định 2826/QĐ-TTg](https://vanban.chinhphu.vn/?classid=0&docid=216355&pageid=27160) và [tin Chính phủ](https://baochinhphu.vn/thu-tuong-chinh-phu-cho-phep-thanh-lap-truong-dai-hoc-tam-anh-102251230130642441.htm). Cần xác minh định danh, bài viwiki, không có statement tại T₁; đây là ngày cho phép thành lập, không mặc nhiên là ngày đi vào hoạt động. Chủ trương cho phép thành lập có từ 2023.

## So sánh Wikidata

Tập đầu vào: 1.000 ứng viên Việt Nam trong sample_1000.csv, không phải mẫu đại diện toàn Wikidata. Lấy revision cuối trước hai mốc, so sánh các giá trị có snaktype=value và rank không deprecated trong 24 thuộc tính: P131, P36, P1376, P6, P488, P169, P286, P35, P39, P19, P20, P50, P57, P161, P58, P276, P159, P137, P840, P361, P197, P17, P495, P27 (24 thuộc tính; danh sách là chuẩn). Chỉ xem giá trị chưa có ở T₁; sửa qualifier trên cùng giá trị không được tính.

- 926 thực thể có bản ở cả hai mốc; 74 không có bản T₁ trong dữ liệu đã thu thập và không đưa vào mẫu so sánh.
- 83 giá trị (theo chủ thể + thuộc tính + giá trị) xuất hiện mới trong 926 thực thể; 82 không có P580/P585 đủ chính xác, 1 có P580 năm 1999 là ứng viên KG-new. Chưa có ứng viên có ngày P580/P585 năm 2025.
- 82/83 = 98,8% chưa có ngày đủ rõ theo bộ lọc, **không phải tỷ lệ loại cuối cùng**: cần tra nguồn ngoài và kiểm tra P571/những cách xác định ngày khác. Chênh lệch statement không tự chứng minh sự kiện New hoặc Updated.
- File dữ liệu: data/week34_vietnam/week34_b_wikidata_deltas_working.csv và week34_b_wikidata_summary.json; mã scripts/week34_b_t2_collect.py và scripts/week34_b_wikidata_analyze.py. Nguồn T₁ tại data/week34_vietnam/t1_audit/, T₂ tại t2_b_work/.

## Hạn chế và bước hoàn thiện

Tạm xử lý quan hệ hành chính theo cùng định danh đã được xác minh, tách fact theo từng cặp chủ thể–quan hệ–đối tượng; phân biệt quyền bộ trưởng và bộ trưởng chính thức, và ghi riêng fact nguồn chính thức chưa có QID để kiểm tra. Cần tiếp tục tra 69 giá trị chưa được kiểm chứng trong nhóm 82 giá trị thiếu ngày, đối chiếu các bản revision, xác minh danh tính, lưu trích dẫn ngắn, ngày hiệu lực, statement ID, nhãn nguồn và kiểm tra độc lập. Số fact đủ tiêu chí chưa xác định; chưa nên tuyên bố hoàn thành đầy đủ phần (b).


---

# Cải thiện khảo sát phần (a) và (b)

Ngày rà soát: 03/12/2026. T₁: hết 31/12/2024; T₂: hết 31/12/2025, giờ Việt Nam. Kết quả làm việc, chưa cập nhật bảng kết quả chính hay tiến độ.

## (a) Popularity, thực thể và bài bot

### Sitelinks tại T₁

Từ revision Wikidata cuối trước T₁, đếm số khóa sitelinks với cùng quy tắc như chỉ số hiện tại (bao gồm các dự án Wikimedia, không chỉ Wikipedia). Có 926/1.000 thực thể có thể tính; 74 không có revision T₁ trong dữ liệu đã thu thập, để trống, không gán 0. Trong 926, có 3 thực thể có danh sách sitelinks rỗng và được đếm đúng bằng 0. So với số thu thập hiện tại, 236/926 giá trị thay đổi. Đây là số liên kết trong bản ghi lúc T₁, không chứng minh thực thể hợp lệ về mặt lịch sử.

Kết quả Spearman theo từng cặp:
| Cặp với sitelinks T₁ | n | rho |
|---|---:|---:|
| Sitelinks hiện tại | 926 | 0,9828 |
| Lượt xem viwiki 2024 | 870 | 0,4750 |
| Lượt xem enwiki 2024 | 461 | 0,6038 |
| fact_pop từ dump 01/11/2026 | 926 | 0,4021 |

Tương quan với fact_pop vẫn dùng hai mốc khác nhau, chỉ để thăm dò; lượt xem có thể bị ảnh hưởng đổi tên trang và giá trị thiếu. Tệp: data/week34_vietnam/sitelinks_t1_improved_working.csv và data/week34_vietnam/sitelinks_t1_correlations_working.csv.

### Kiểm tra 111 trường hợp không đủ tiêu chí tự động tại T₁

47 trường hợp không khớp loại trực tiếp nhưng có thuộc tính Việt Nam và nhãn/bài tiếng Việt; 34 khớp loại nhưng thiếu thuộc tính Việt Nam trực tiếp; 23 thiếu cả hai; 5 khớp loại và thuộc tính Việt Nam nhưng thiếu nhãn/bài tiếng Việt; 2 còn lại thiếu kết hợp điều kiện khác. Đây là thông tin thiếu trong bản Wikidata, không kết luận thực thể không liên quan Việt Nam. Tập cần đối chiếu: data/week34_vietnam/t1_audit_working.csv.

### Kiểm tra 5 trang do tài khoản có quyền bot cục bộ tạo

Dựa vào revision viwiki cuối trước T₁, truy vấn kích thước wikitext gốc (byte):
| Thực thể | Revision | Byte |
|---|---:|---:|
| Nguyễn Thanh Toàn | 71505543 | 3394 |
| Nguyễn Danh Trình | 68040239 | 4911 |
| Phạm Quang Khải | 66874374 | 1848 |
| Vạn Khánh | 68433893 | 1504 |
| Tân Hưng Tây | 71515073 | 11748 |

Không trang nào dưới ngưỡng thăm dò 1.000 byte tại T₁. Ngưỡng này chưa được cô duyệt và byte wikitext không tương đương độ dài văn bản hiển thị hay định nghĩa bài sơ khai. Chưa kiểm tra bot toàn cục, 45 trang chưa phân loại hoặc lịch sử tạo bị ẩn; không suy ra tỷ lệ bài bot-stub toàn mẫu bằng 0. Dữ liệu API: data/week34_vietnam/bot_survey/t1_bot_pages_size_working.json. Kết quả hai trang ngắn theo độ dài hiện tại ở báo cáo cũ không áp dụng ngược cho T₁.

## (b) Kiểm chứng statement được thêm sau T₁

Trong 83 giá trị chênh lệch ở 24 quan hệ và 926 thực thể có hai bản, 82 trước đó chưa có ngày P580/P585 đủ rõ. Đã đối chiếu 13/82: 9 có nguồn độc lập trước T₁; 4 có phiên bản Wikipedia trước T₁ và được đối chiếu thêm nguồn. Các quan hệ này được ghi nhận trước T₁, phân loại KG-new. Còn 69/82 chưa được kiểm chứng theo cách này; không gán nhãn New hay loại tự động. Trường hợp có P580 năm 1999 trong 83 là ứng viên KG-new riêng, chưa tính là một trong 13 trên.

| Phim | Quan hệ | Người | Nguồn trước T₁ |
|---|---|---|---|
| 12A và 4H | đạo diễn P57 | Bùi Thạc Chuyên | [VOV, 2013](https://vov.vn/van-hoa/dien-anh/di-tim-nguoi-xua-trong-bo-phim-12a-va-4h-282128.vov) |
| Vũ khúc con cò | đạo diễn P57 | Nguyễn Phan Quang Bình | [VietNamNet, 2022](https://vietnamnet.vn/dan-sao-dong-vu-khuc-con-co-sau-20-nam-ra-sao-819968.html) |
| Vũ khúc con cò | biên kịch P58 | Nguyễn Quang Sáng | cùng nguồn VietNamNet |
| Vũ khúc con cò | biên kịch P58 | Thu Bồn | cùng nguồn VietNamNet |
| Vũ khúc con cò | biên kịch P58 | Nguyễn Duy | cùng nguồn VietNamNet |
| Vũ khúc con cò | diễn viên P161 | Chi Bảo | cùng nguồn VietNamNet |
| Vũ khúc con cò | diễn viên P161 | Đỗ Hải Yến | cùng nguồn VietNamNet |
| Đào, phở và piano | đạo diễn P57 | Phi Tiến Sơn | [Báo Nam Định, 08/03/2024, trang 4](https://baonamdinh.vn/file/e7837c02816d130b0181a995d7ad7e96/upload/xdata/202403/20240308075431bao_cuoi_tuan_5785.pdf#page=4) |

Định danh, statement ID và revision hai mốc: data/week34_vietnam/week34_b_kgnew_reviewed_working.csv. Nguồn độc lập xác nhận quan hệ đã được công bố trước T₁; statement vắng trong bản T₁ và có trong bản T₂ theo dữ liệu đã trích. Cần kiểm tra độc lập lần nữa trước khi chốt benchmark.

Kết quả từ các nhóm nguồn chính thức cũ là 3 ứng viên New và 5 trường hợp Updated có bằng chứng nguồn trước/sau; đợt mới tìm thêm 6 ứng viên New ngày phát hành/bắt đầu, chưa đồng nghĩa đủ chuẩn benchmark. Còn cần kiểm tra 69 statement chưa rõ, 74 thực thể thiếu revision T₁, định danh hành chính cũ/mới và các mốc hiệu lực; không thể xem khảo sát toàn bộ nguồn 6.2 là hoàn thành.


### Kiểm tra bổ sung fact_pop tại T₁

Đối chiếu revision Wikidata cho từng cặp chủ thể–thuộc tính–đối tượng, không chỉ dựa vào tên hay statement ID: 867 được ghi tại T₁, 59 không được ghi, 74 không có bản có thể đối chiếu. Trong 867 có 810 thuộc nhóm thực thể đáp ứng kiểm tra tự động. Ở 810 này, Spearman fact_pop với sitelinks T₁ là 0,4140 (n=810), với lượt xem viwiki 2024 là 0,6790 (n=766). fact_pop vẫn tính trên dump 2026. Tệp kiểm chứng: data/week34_vietnam/fact_pop_t1_statement_check_working.csv. 816/1.000 fact_pop dùng các thuộc tính P17/P27/P495, nên mẫu quan hệ chưa đa dạng và cần kiểm tra ảnh hưởng khi diễn giải.


## Bổ sung kiểm chứng ngày 04/12/2026

### (a) Khoảng bất định cho khảo sát bot

Với đúng mẫu phân tầng 200 trang từ tập 1.000 ứng viên, tính khoảng bảo thủ đồng thời 95% bằng phân bố siêu bội theo từng tầng và hiệu chỉnh Bonferroni, gán toàn bộ trường hợp chưa biết về hai cực: **0,6% đến 43,4%**. Khoảng này chỉ nói về chỉ báo quyền bot cục bộ lúc tạo, với giả định mẫu được chọn ngẫu nhiên trong từng tầng và các trường hợp đã phân loại là đúng. Nó không bao phủ bot toàn cục, lịch sử quyền bị thiếu, định nghĩa bot-stub hay sai lệch do cách chọn tập 1.000. Khoảng rộng cho thấy dữ liệu chưa đủ để kết luận tỷ lệ chính xác. Chi tiết: data/week34_vietnam/bot_survey/bot_sensitivity_interval_working.csv.

Trong 74 QID không có revision Wikidata trước T₁, có 8 tiêu đề hiện tại có revision viwiki trước T₁; đây là bằng chứng bài dưới tiêu đề đó đã tồn tại, chưa chứng minh QID và thực thể tương ứng có cùng danh tính tại T₁. Không tự động xếp 8 trường hợp là hợp lệ.

### (b) Sáu ứng viên New từ fact thời gian năm 2025

Mỗi hàng là một statement ở Wikidata T₂, QID không tìm được revision trước T₁; có nguồn ngoài hỗ trợ sự kiện năm 2025. Chưa coi là fact cuối cùng: cần kiểm tra định danh trước/sau, ngữ nghĩa P577/P580, nguồn và người kiểm tra độc lập.

| QID / thực thể | Fact tại T₂ | Nguồn độc lập | Điều cần lưu ý |
|---|---|---|---|
| Q135525493 — Hoàng tử quỷ | P577: năm 2025 | [Liên hoan phim Đà Nẵng](https://danaff.vn/phim-du-thi/phim-id1/hoang-tu-quy-id323) | Wikidata chỉ có độ chính xác năm. |
| Q131912021 — Tiệm ăn của quỷ | P580: 26/01/2025 | [VietNamNet](https://vietnamnet.vn/series-kinh-di-viet-nam-dau-tien-tiem-an-cua-quy-len-song-2365596.html) | Nguồn nói công chiếu, P580 là thời điểm bắt đầu; bản T₂ không có sitelink viwiki. |
| Q136652736 — Thám tử Kiên: Kỳ án không đầu | P577: 28/04/2025 | [VnEconomy](https://vneconomy.vn/cuoc-dua-doanh-thu-phong-ve-dip-le-30-4-phim-viet-chiem-uu-the.htm) | Ngày chiếu rộng rãi; đã có chiếu sớm 25/04. |
| Q135943665 — Love in Vietnam | P577: 12/09/2025 | [Thể thao & Văn hóa](https://thethaovanhoa.vn/print-20260125111403656.htm) | Nguồn nói phát hành ở Ấn Độ; phim chiếu liên hoan trước đó, P577 thiếu qualifier địa điểm. |
| Q135484611 — Tử chiến trên không | P577: 19/09/2025 | [Công an nhân dân](https://cand.vn/tung-bung-ra-mat-tu-chien-tren-khong-phim-hanh-dong-ngoan-muc-cua-dien-anh-cand-post781807.html) | Ngày chiếu rộng rãi; có suất chiếu sớm. |
| Q135983795 — Khế ước bán dâu | P577: 12/09/2025 | [Thể thao & Văn hóa](https://thethaovanhoa.vn/phim-khe-uoc-ban-dau-tron-tria-nhung-chua-dot-pha-20250915054658453.htm) | Ngày chiếu toàn quốc; có suất chiếu sớm. |

Tệp có statement ID và revision: data/week34_vietnam/week34_b_new_2025_working.csv. Không tìm thấy revision T₁ dưới QID không tự chứng minh không có thực thể/statement dưới định danh khác.

### (b) Bốn KG-new bổ sung và 16 dấu hiệu cần rà

Đã kiểm tra thêm bốn quan hệ đã xuất hiện trong revision viwiki trước T₁: đạo diễn Trần Quốc Trọng của 12A và 4H; biên kịch Nguyễn Thu Dung của 12A và 4H; diễn viên Quốc Quân của Vượt qua bến Thượng Hải; biên kịch Trần Đắc của Bông sen. Các nguồn đối chiếu gồm [Bộ Văn hóa, Thể thao và Du lịch](https://bvhttdl.mediacdn.vn/document/2021/1/7/cv33-1610006755295.pdf#page=7), [Tuổi Trẻ](https://tuoitre.vn/xem-phim-vuot-qua-ben-thuong-hai-415148.htm), [VTV](https://vtv.vn/nguyen-tac-van-hoc-cua-phim-12a-va-4h-co-them-phien-ban-ve-tuoi-truong-thanh-ruc-ro-100260613181939334.htm) và [danh mục thư viện](https://lib.hcmue.edu.vn/sites/default/files/Danh%20muc%202001-2010.pdf#page=3127). VTV công bố sau T₁ và danh mục thư viện chưa xác định ngày công bố, nên thời điểm trước T₁ dựa vào revision Wikipedia cũ, không khẳng định mọi nguồn đối chiếu đều xuất bản trước T₁. Tại đợt kiểm tra này, số KG-new sơ bộ là 12/82; sau đó đã bổ sung thêm một fact, thành 13/82; cần kiểm tra độc lập trước khi chốt.

Đã tải 42 revision viwiki trước T₁ cho 42 chủ thể có chênh lệch. Dò trường thông tin tìm được 20 dấu hiệu; 4 đã đưa vào 12 KG-new ở đợt đó. Sau khi kiểm chứng thêm trụ sở Ngân hàng Phương Đông, **15 dấu hiệu còn lại chưa gán nhãn**. Đặc biệt, địa chỉ chứa tên tỉnh/thành không tự chứng minh quan hệ đơn vị hành chính trực tiếp; tên trùng cũng cần so khớp. Tệp dấu vết: data/week34_vietnam/week34_b_wiki_t1_evidence_working.csv; revision thô: data/week34_vietnam/week34_b_vi_t1_revision_working.json.


## Bổ sung kiểm tra độ nhạy và nguồn — 04/12/2026

### (a) Độ nhạy của lượt xem và loại quan hệ

Các số sau là tương quan Spearman với fact_pop từ bản viwiki năm 2026, chỉ nhằm xem kết quả thay đổi thế nào theo giả định; không coi dữ liệu thiếu là đã được bổ sung.

| Kịch bản lượt xem viwiki 2024 | Số cặp | Spearman |
|---|---:|---:|
| Chỉ 12 tháng trả về đầy đủ | 875 | 0,6304 |
| Thêm 37 trang có dữ liệu một phần, lấy tổng quan sát | 912 | 0,6064 |
| Giả định mọi tháng/trang thiếu là 0 | 1.000 | 0,5427 |

Wikimedia cho biết 404 và tháng thiếu có thể là 0 **hoặc** dữ liệu chưa được nạp; do đó hai kịch bản sau không phải số lượt xem đã xác minh. Các tiêu đề cũ có thể trùng, đổi tên hoặc chuyển hướng; không tự cộng số nếu chưa kiểm tra lịch sử. Xem [hướng dẫn dữ liệu thiếu của Wikimedia](https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/documentation/troubleshooting.html). Lượt xem theo tháng tính theo ngày UTC, nên khoảng năm 2024 không trùng chính xác khoảng 12 tháng theo giờ Việt Nam: lệch bảy giờ ở cả đầu và cuối khoảng. Số tại T₁ nên được xem là xấp xỉ theo múi giờ cho đến khi xử lý được biên thời gian.

Tách theo loại quan hệ của fact: với nhóm P17/P27/P495, fact_pop so với lượt xem viwiki là **0,5516** (n=704); với nhóm quan hệ còn lại là **0,6381** (n=171). Đây là phân tích thăm dò trên hai nhóm khác nhau, không chứng minh khác biệt có ý nghĩa thống kê; cả hai vẫn sử dụng fact_pop năm 2026. Dữ liệu: data/week34_vietnam/pageviews_missing_sensitivity_working.csv và data/week34_vietnam/fact_pop_relation_sensitivity_working.csv.

### (b) Bổ sung nguồn trước T₁

Đối chiếu báo cáo bán niên 2024 do [Ngân hàng TMCP Phương Đông công bố](https://webocb-api.ocb.com.vn/Resources/Files/20240827133856_cbtt-dinh-ky-ban-nien-2024-tinh-hinh-tai-chinh.pdf#page=2): trụ sở ngân hàng tại Thành phố Hồ Chí Minh đã được ghi trước T₁, trong khi giá trị P159 tương ứng chỉ xuất hiện trong revision Wikidata T₂. Đây là thêm **1 KG-new sơ bộ**, không phải fact New. Tổng nhóm thiếu ngày đã kiểm chứng tăng từ 12 lên 13/82; còn 69 cần rà.

Đã tìm được nguồn trước T₁ về địa chỉ của năm cơ sở: Học viện Ngân hàng, Đại học Quảng Nam, Đại học Thái Bình Dương, Đại học Đại Nam và Học viện Phụ nữ Việt Nam. Các nguồn được ghi tại data/week34_vietnam/week34_b_location_source_candidates_working.csv. Chưa cộng chúng vào KG-new vì địa chỉ của một cơ sở chưa đủ chứng minh chính xác quan hệ P131 của cả tổ chức hoặc cấp hành chính trực tiếp.

Những kết quả này không thay thế kiểm tra độc lập và không thay đổi số ứng viên New/Updated từ nguồn văn bản.
