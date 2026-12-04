# Báo cáo khảo sát tuần 3–4 — kết quả từng phần

Ngày thu thập: 03/12/2026. T₁: hết ngày 31/12/2024 theo giờ Việt Nam; ranh giới UTC loại trừ 2024-12-31T17:00:00Z. T₂ chính thức chưa được cố định. **Chưa đạt đầy đủ tiêu chí tuần 3–4.**

## Mẫu và khả năng tái lập

Lấy ngẫu nhiên 1.000 trang namespace 0 hiện có từ API random của viwiki, khử trùng theo page ID và giữ 1.000 trang đầu. Danh sách và các phản hồi API được lưu trong `data/week34/`, cùng bảng `survey.csv`, `summary.json` và các script `scripts/week34_*.py`. API random không dùng seed do người thực hiện đặt; có thể phân tích lại mẫu đã lưu, không thể tái tạo cùng mẫu bằng cách yêu cầu API chọn lại. Đây là mẫu trang hiện còn, không phải mẫu ngẫu nhiên của toàn bộ thực thể tại T₁: bài bị xóa, chuyển tên, trang định hướng, bài mới và lệch theo loại thực thể có thể ảnh hưởng. Cần phân tầng và đánh giá sai lệch trước khi áp dụng cho benchmark.

Trong 1.000 trang, 995 có QID, 12 trang định hướng. Sau khi yêu cầu có QID, không là trang định hướng và revision đầu trước ranh giới T₁, còn **974 trang**. Revision đầu hiện công khai không chứng minh không có lịch sử bị xóa hoặc chuyển trang. Thông tin trang, nhóm người dùng và sitelinks là trạng thái lúc thu thập, không phải snapshot T₁.

## Popularity và tương quan

- Có đủ 12 tháng lượt xem 2024 cho **938/1.000** trang theo tên hiện tại. Các trang thiếu tháng không được tính là 0; lượt xem của tên cũ trước khi đổi tên chưa được gộp. Chỉ số dựa trên tháng UTC, nên không hoàn toàn trùng ranh giới cuối ngày giờ Việt Nam.
- Có số sitelinks hiện tại của **995/1.000** trang. Đây là chỉ số toàn cầu gần đúng theo số liên kết Wikipedia và dự án Wikimedia, không phải pageviews tiếng Anh; chỉ số này không phản ánh trạng thái tại T₁.
- Trên **936** trang có đủ 12 tháng lượt xem, sitelinks và thời điểm tạo trước T₁, hệ số **Spearman ρ = 0,5283**. Phép tính này chưa loại trang định hướng và chưa phân tầng loại thực thể; chỉ là tương quan thăm dò, không chứng minh nguyên nhân hoặc chất lượng định nghĩa F/R.
- Chưa tính được `fact_pop` theo đồng xuất hiện trong câu viwiki, inlinks và pageviews tiếng Anh; chưa có tương quan với các chỉ số đó hoặc median theo loại thực thể. Vì vậy chưa đủ căn cứ chốt định nghĩa popularity theo yêu cầu.

## Ước lượng bài bot

Trong 974 trang có QID, không định hướng và tạo trước T₁, **6/974 (0,62%)** có người tạo thuộc nhóm bot *hiện tại*. Nếu đồng thời dùng ngưỡng độ dài trang hiện tại dưới 1.000 byte như quy tắc thử nghiệm, có **1/974 (0,10%)**; có 70/974 trang dưới ngưỡng đó.

Đây chỉ là ước lượng rất sơ bộ, không phải tỷ lệ bài bot thực sự tại T₁: quyền bot có thể đã thay đổi, có bot toàn cục hoặc tài khoản không mang cờ, trang có thể đã được mở rộng, và ngưỡng 1.000 byte chưa được hiệu chỉnh bằng mẫu người kiểm tra. Độ dài là byte wikitext hiện tại, không phải độ dài bài tại thời điểm tạo. Cần rà quyền lịch sử, bổ sung dấu hiệu bot toàn cục và kiểm tra mẫu thủ công.

## Fact New và Updated

Xem [bảng nguồn và ứng viên](week34_sources.md): bước đầu có 3 ứng viên thay đổi nhân sự và 1 sự kiện cho phép thành lập cơ sở giáo dục sau T₁. Chưa có con số fact đủ điều kiện theo từng nguồn: T₂ chưa chốt, định danh, trạng thái Wikidata tại T₁/T₂ và tính duy nhất chưa được xác minh. Không suy từ 3.321 đơn vị hành chính thành 3.321 fact Updated.

## Việc cần tiếp tục

1. Chọn corpus viwiki có mốc rõ ràng, tính fact_pop theo câu và aliases; lấy inlinks, pageviews tiếng Anh, định danh loại thực thể và kiểm tra độ phủ. Tính lại tương quan trong mẫu phù hợp và theo loại.
2. Kiểm tra thủ công, lịch sử quyền bot và đặc trưng bài tại T₁; báo cáo độ bất định và sai số mẫu.
3. Chốt T₂; lập bảng từng fact từ hành chính, nhân sự, thực thể mới và Wikidata với bằng chứng, giá trị cũ/mới, thời điểm, statement/QID, các trường hợp loại và lý do; ước lượng chain khả dụng.
4. Tổng hợp kết quả và đề xuất quy mô VI-TI/VI-UPD cho GVHD. Hiện chưa thể khẳng định hoàn thành tuần 3–4 hoặc đạt kích thước benchmark.
