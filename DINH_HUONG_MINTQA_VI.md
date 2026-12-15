# Định hướng khóa luận: MINTQA-VI

**Benchmark hỏi đáp đa bước tiếng Việt đánh giá LLM trên tri thức mới, tri thức bị cập nhật và tri thức ít phổ biến**

> **Bài báo nền tảng:** He et al. (2026). *MINTQA: A Multi-Hop Question Answering Benchmark for Evaluating LLMs on New and Long-tail Knowledge*. ACL 2026, tr. 445–479. https://aclanthology.org/2026.acl-long.18
>
> **Dữ liệu gốc:** https://github.com/probe2/multi-hop, bản đầy đủ trên Hugging Face: `probejie/MINTQA`.
>
> Các mục đánh dấu **[cần kiểm tra]** là thông tin sinh viên cần tự xác minh và ghi lại nguồn trước khi dùng.

---

## 1. Mục tiêu

Xây dựng một **benchmark hỏi đáp đa bước (1–4 hop) bằng tiếng Việt**, dùng để đo khả năng của LLM, khi không có và khi có truy hồi (RAG), trước ba loại tri thức:

- tri thức **phổ biến** và **ít phổ biến** (long-tail);
- tri thức **cũ** và **mới** (xuất hiện sau knowledge cutoff của mô hình);
- tri thức **bị cập nhật**, tức giá trị cũ đã bị thay bằng giá trị mới. Bài MINTQA gốc không có trục này.

**Không dịch MINTQA sang tiếng Việt**, vì ba lý do:
- thực thể trong MINTQA chủ yếu là thực thể phương Tây;
- độ phổ biến ở MINTQA đo trên Wikipedia tiếng Anh;
- bản dịch không trả lời được câu hỏi "LLM biết gì về tri thức tiếng Việt".

**Điểm riêng của khóa luận:**
1. Độ phổ biến đo theo **phạm vi tiếng Việt** (Wikipedia tiếng Việt, viết tắt viwiki), tách riêng với độ phổ biến toàn cầu.
2. **Tập Updated là đóng góp chính.** Tập này khai thác đợt sắp xếp đơn vị hành chính năm 2025 (sáp nhập tỉnh và xã, bỏ cấp huyện) và các thay đổi nhân sự 2025–2026. Đây là các thay đổi lớn, có ngày hiệu lực rõ ràng và đặc thù cho Việt Nam.

---

## 2. Câu hỏi nghiên cứu

| RQ | Nội dung | Yêu cầu |
|---|---|---|
| RQ1 | Khi chỉ dùng kiến thức tham số, LLM làm tốt đến đâu trên câu hỏi tiếng Việt, theo số hop, độ phổ biến và thời gian? | Bắt buộc |
| RQ2 | RAG trực tiếp giúp được bao nhiêu? Bộ truy hồi nào hợp với tiếng Việt? | Bắt buộc |
| RQ3 | Chiến lược phân rã rồi truy hồi (DTR) có lợi hơn RAG trực tiếp không, và với kích thước mô hình nào? | Bắt buộc |
| RQ4 | Khi tri thức đã bị cập nhật, mô hình trả lời theo giá trị cũ hay giá trị mới? Ngữ cảnh truy hồi có sửa được không? | Bắt buộc, là đóng góp chính |
| RQ5 | Cùng một fact, câu trả lời bằng tiếng Việt và tiếng Anh có khác nhau không? | Tùy chọn (Phụ lục A) |
| RQ6 | Một bộ phân loại theo loại tri thức có giảm được số lần truy hồi mà vẫn giữ accuracy không? | Tùy chọn (Phụ lục B) |

Chỉ làm RQ5 và RQ6 khi RQ1–RQ4 đã hoàn thành.

---

## 3. Sản phẩm cần đạt

1. **Bộ dữ liệu MINTQA-VI**, khoảng 1.500–2.000 câu:

   | Tập | Nội dung | Số câu |
   |---|---|---:|
   | VI-POP | Tri thức phổ biến và ít phổ biến | ~800 |
   | VI-TI | Tri thức cũ và mới | ~500 |
   | VI-UPD | Tri thức bị cập nhật, có đáp án cũ và đáp án mới | ~300 |

   Dữ liệu theo đúng định dạng ở mục 5.
2. **Mã nguồn xây dựng dữ liệu và đánh giá**, chạy lại được từ đầu (mục 10).
3. **Bảng kết quả** của 4–5 LLM × 3 bộ truy hồi × các chiến lược trả lời (mục 7).
4. **Báo cáo kiểm chứng nhãn** (mục 9) và **báo cáo người kiểm tra** (mục 6.6).
5. **Quyển khóa luận** theo cấu trúc ở mục 13.

---

## 4. Dữ liệu MINTQA gốc

Trước khi làm, sinh viên cần tải dữ liệu gốc, đọc kỹ và tự chạy lại các thống kê dưới đây.

### 4.1. Định dạng

Có hai file `MINTQA-POP.json` (17.887 câu) và `MINTQA-TI.json` (10.479 câu), ở dạng JSONL: mỗi dòng là một object.

```json
{
  "triple": [["Cachapoal Province", "country", "Chile"],
             ["Chile", "capital", "Santiago"],
             ["Santiago", "located in or next to body of water", "Mapocho River"]],
  "question": "Which body of water is located in or next to the capital of the country where Cachapoal Province is situated?",
  "subquestion": ["In which country is Cachapoal Province located?", "What is the capital of Chile?", "Which body of water is Santiago located in or next to?"],
  "subanswer": ["Chile", "Santiago", "Mapocho River"],
  "type": ["F", "F", "R"],
  "answer": "Mapocho River",
  "facts": ["Cachapoal Province located in ..., Cachapoal Province country Chile, ...", "Chile ...", "Santiago ..."]
}
```

| Trường | Ý nghĩa |
|---|---|
| `triple` | Chuỗi fact. Mỗi phần tử là `[chủ thể, quan hệ, đối tượng]` dạng nhãn chữ. Chuỗi luôn liên thông và `answer` là đối tượng của triple cuối |
| `type` | Nhãn của từng hop. Tập POP dùng `F` (phổ biến) / `R` (ít phổ biến); tập TI dùng `N` (mới) / `O` (cũ) |
| `subquestion`, `subanswer` | Câu hỏi con và đáp án con. Chỉ có khi số hop ≥ 2 |
| `facts` | Mỗi hop một chuỗi, là các fact quanh chủ thể của hop đó được nối lại thành văn bản. Đây là ngữ cảnh dùng cho truy hồi |

### 4.2. Thống kê

| Tập | 1 hop | 2 hop | 3 hop | 4 hop | Số quan hệ | Tỷ lệ nhãn |
|---|---:|---:|---:|---:|---:|---|
| POP | 5.894 | 4.428 | 4.664 | 2.901 | 140 | F 29% / R 71% |
| TI | 3.949 | 2.198 | 2.057 | 2.275 | 189 | N 52% / O 48% |

Các điểm cần chú ý:
- Câu 1-hop chiếm khoảng 1/3 mỗi tập.
- Mọi hop đều được gán một trong hai nhãn.
- Tập TI không có câu nào có đáp án là số hay ngày tháng.

### 4.3. Những hạn chế của dữ liệu gốc mà MINTQA-VI phải tránh

- **Không có định danh Wikidata (QID).** `facts` được gộp theo tên thực thể nên bị lẫn các thực thể trùng tên. Ví dụ, ngữ cảnh của "Santiago" (Chile) có cả fact về các Santiago ở Cuba và Costa Rica.
- **Lỗi dữ liệu:**
  - có ký tự hỏng do lỗi mã hóa;
  - một số câu có số nhãn `type` khác số triple;
  - có câu hỏi trùng lặp;
  - không có `id` cho từng câu, cũng không có trường số hop.

---

## 5. Định dạng dữ liệu MINTQA-VI

### 5.1. Một bản ghi

Bản ghi giữ đủ 7 trường của MINTQA, với giá trị bằng tiếng Việt, để dùng lại được cách đánh giá của bài gốc. Ngoài ra có thêm các trường phục vụ tái lập và chấm điểm.

```json
{
  "id": "vi-upd-000042",
  "subset": "UPD",
  "num_hops": 1,
  "question": "Tính đến tháng 7 năm 2025, trung tâm hành chính của tỉnh An Giang đặt tại đâu?",
  "answer": "Rạch Giá",
  "answer_aliases": ["thành phố Rạch Giá", "phường Rạch Giá"],
  "subquestion": ["Tính đến tháng 7 năm 2025, trung tâm hành chính của tỉnh An Giang đặt tại đâu?"],
  "subanswer": ["Rạch Giá"],
  "type": ["U"],
  "triple": [["An Giang", "trung tâm hành chính", "Rạch Giá"]],
  "triple_ids": [["Q...", "P36", "Q..."]],
  "statement_ids": ["Q...$..."],
  "facts": ["An Giang là một tỉnh của Việt Nam. Trung tâm hành chính của An Giang là Rạch Giá. ..."],
  "pop": [{"fact_pop": 12, "vi_views": 154000, "global_pop": 0.41}],
  "time": [{"in_t1": false, "event_time": "2025-07-01", "label_source": "official_doc"}],
  "update": {"old_answer": "Long Xuyên", "new_answer": "Rạch Giá", "effective_date": "2025-07-01", "source_url": "..."},
  "gen": {"model": "<tên + phiên bản mô hình sinh câu hỏi>", "self_check": "pass", "attempts": 1},
  "review": {"human_checked": false}
}
```

> Đây là ví dụ minh họa định dạng. Mọi giá trị cụ thể (trung tâm hành chính, ngày hiệu lực, bí danh, điểm số) **[cần kiểm tra]** với nguồn chính thức.

### 5.2. Ý nghĩa các trường bổ sung

| Trường | Ý nghĩa |
|---|---|
| `id`, `subset`, `num_hops` | Định danh câu hỏi; tập con (`POP` / `TI` / `UPD`); số hop |
| `answer_aliases` | Các cách gọi khác của đáp án, dùng khi chấm điểm. Lấy từ aliases tiếng Việt trên Wikidata, bổ sung thủ công các trường hợp hay gặp (TP.HCM / Thành phố Hồ Chí Minh / Sài Gòn) |
| `triple_ids` | QID và PID tương ứng với `triple`. Đây là khóa thật của dữ liệu |
| `statement_ids` | ID statement trên Wikidata của từng fact |
| `pop` | Điểm độ phổ biến dạng liên tục của từng fact (mục 6.3) |
| `time` | Thông tin thời gian của từng fact. `label_source` cho biết nhãn thời gian lấy từ đâu: `wikidata_qualifier`, `inception`, `viwiki_created` hay `official_doc` |
| `update` | Chỉ có ở VI-UPD: đáp án cũ, đáp án mới, ngày hiệu lực và nguồn |
| `gen`, `review` | Thông tin về lúc sinh câu hỏi và về việc kiểm tra bằng người |

### 5.3. Quy ước bắt buộc

- **Nhãn `type`:**
  - VI-POP dùng `F` / `R`;
  - VI-TI dùng `N` / `O`;
  - VI-UPD dùng `U` cho hop bị cập nhật và `O` cho các hop còn lại.
- **`subquestion` và `subanswer` luôn có**, kể cả câu 1-hop. Khi đó chúng bằng chính câu hỏi chính và đáp án.
- **Mọi thứ gắn với QID.** `facts` được sinh theo QID, không theo tên thực thể. Câu tuyến tính hóa phải dùng **template tiếng Việt viết riêng cho từng quan hệ**, không ghép kiểu "chủ thể quan hệ đối tượng".
- **Mã hóa:** file JSONL dùng UTF-8, chuỗi ở chuẩn Unicode NFC.
- **Có script xuất thêm bản "chuẩn MINTQA"**: chỉ giữ 7 trường gốc, và bỏ `subquestion`/`subanswer` ở câu 1-hop. Bản này dùng để chạy được code của bài gốc.
- **Kiểm tra tự động trước khi xuất.** Script xuất dừng lại nếu vi phạm bất kỳ điều nào sau:
  - `len(type) == len(triple) == num_hops == len(subquestion) == len(subanswer)`;
  - chuỗi liên thông theo QID: đối tượng của hop i là chủ thể của hop i+1;
  - `answer == triple[-1][2] == subanswer[-1]`;
  - không trùng `id`, không trùng câu hỏi;
  - không có ký tự hỏng `�`;
  - với VI-UPD, phải có `update.old_answer` và `update.new_answer`, và hai giá trị này khác nhau.

---

## 6. Quy trình xây dựng dữ liệu

```
[Wikidata tại T1]   [Wikidata tại T2]   [viwiki + pageviews]   [Văn bản chính thức 2025–2026]
        │                   │                   │                        │
        └── (A) Trích fact có nhãn tiếng Việt ──┤                        │
                            │                   │                        │
                  (B) Nhãn thời gian      (C) Độ phổ biến                │
                   O / N / U ◄───────────────────────────────────────────┘
                            │                   │
                            └── (D) Lấy mẫu chuỗi 1–4 hop ──┐
                                                            │
                               (E) Sinh câu hỏi bằng LLM + tự kiểm tra
                                                            │
                               (F) Người kiểm tra một mẫu 300 câu
                                                            │
                               (G) Xuất dữ liệu (mục 5) + đánh giá (mục 7)
```

### 6.1. (A) Trích fact

- **Trạng thái Wikidata tại hai mốc T₁ và T₂.**
  - T₂ là thời điểm hiện tại.
  - T₁ có thể lấy từ bản dump cũ (trên dumps.wikimedia.org hoặc Internet Archive). Cách khác là dựng lại từ **lịch sử revision** của từng thực thể qua Wikidata API: lấy revision cuối cùng trước T₁. Cách thứ hai chạy được với vài chục nghìn thực thể.
- **Lọc sớm:** chỉ giữ thực thể có bài viwiki hoặc có nhãn tiếng Việt.
- **Mỗi fact lưu đủ:** `statement_id`, `s`, `r`, `o`, `rank`, các qualifier thời gian (P580 start time, P582 end time, P585 point in time) và P571 inception của thực thể nếu có.
- **Chọn quan hệ:**
  - chọn khoảng 40–80 quan hệ dễ diễn đạt thành câu hỏi tự nhiên;
  - bỏ các quan hệ định danh, như ID ngoài hay mã số;
  - ưu tiên các quan hệ hay thay đổi theo thời gian: P131 (thuộc đơn vị hành chính), P36 (thủ phủ), P1376 (là thủ phủ của), P6 (người đứng đầu chính quyền), P488 (chủ tịch), P169 (giám đốc điều hành), P286 (huấn luyện viên trưởng), P35 (nguyên thủ), P39 (chức vụ).
- **Bài do bot tạo:** viwiki có nhiều bài sơ khai do bot tạo (về loài sinh vật, xã...). Gắn cờ `bot_stub` dựa vào độ dài bài và người tạo bài, rồi giới hạn tỷ lệ các bài này trong từng loại thực thể.

### 6.2. (B) Nhãn thời gian

**Chọn mốc:**
- **T₁ phải muộn hơn hoặc bằng knowledge cutoff muộn nhất trong nhóm mô hình mở chính.** Nếu không, fact "mới" có thể đã nằm trong dữ liệu huấn luyện.
- Ghi cutoff của từng mô hình vào bảng thực nghiệm. Nếu không tìm được cutoff công bố thì ghi ngày phát hành và nói rõ điều đó **[cần kiểm tra]**.
- Mô hình có cutoff muộn hơn T₁ (thường là mô hình đóng) vẫn được đánh giá, nhưng báo cáo riêng.

**Nhãn cho từng fact:**

| Nhãn | Điều kiện |
|---|---|
| **O** (Old) | Statement có ở cả T₁ và T₂, giá trị không đổi |
| **N** (New) | Statement không có ở T₁ **và** sự kiện xảy ra sau T₁. Thời điểm sự kiện lấy từ P580/P585/P571, ngày tạo bài viwiki của thực thể, hoặc ngày hiệu lực ghi trong văn bản chính thức |
| **U** (Updated) | Cùng `(s, r)` nhưng object ở T₁ khác object rank preferred ở T₂; hoặc object cũ đã có P582 end time; hoặc văn bản chính thức đã thay giá trị cũ |
| *KG-new* (loại bỏ) | Statement không có ở T₁ nhưng sự kiện xảy ra trước T₁: chỉ mới với Wikidata chứ không mới với thế giới |

**Nguồn tri thức New và Updated.** Wikidata tiếng Việt rất ít khi được ghi qualifier thời gian. Vì vậy chỉ so sánh hai trạng thái Wikidata thường cho rất ít fact đạt chuẩn New. Cần chủ động khai thác thêm các nguồn sau, theo thứ tự ưu tiên:
1. **Sắp xếp đơn vị hành chính 2025:**
   - tỉnh và xã sau sáp nhập;
   - trung tâm hành chính mới;
   - đơn vị cấp trên mới của từng xã.

   Ngày hiệu lực lấy theo nghị quyết **[cần kiểm tra số hiệu và ngày của từng nghị quyết]**.
2. **Thay đổi nhân sự 2025–2026:** bộ trưởng, chủ tịch hoặc bí thư tỉnh, lãnh đạo doanh nghiệp, huấn luyện viên. Đối chiếu với quyết định bổ nhiệm hoặc thông cáo chính thức.
3. **Thực thể mới:** sự kiện, công trình, giải thưởng có bài viwiki được tạo sau T₁.
4. **Fact được thêm vào Wikidata sau T₁ nhưng không ghi ngày:** chỉ dùng khi xác định được thời điểm từ nguồn khác. Nếu không xác định được thì loại, và báo cáo tỷ lệ bị loại.

Mỗi fact lấy từ văn bản ngoài Wikidata phải lưu URL, đoạn trích, ngày truy cập, và đặt `label_source = "official_doc"`.

**Nhãn cho câu hỏi:**
- Giữ mẫu nhãn theo từng hop như MINTQA, ví dụ `["N","O","O"]`.
- **Không loại các câu hỗn hợp** (vừa có fact cũ vừa có fact mới) khỏi phân tích chính. Bài gốc cho thấy mô hình kém nhất chính ở nhóm này.
- Câu VI-UPD phải nói rõ mốc thời gian, ví dụ "hiện nay" hoặc "tính đến năm X".

### 6.3. (C) Nhãn độ phổ biến

**Đo chính, ở cấp fact:**
- `fact_pop(s, r, o)` = số câu trong viwiki chứa đồng thời tên (hoặc bí danh) của `s` và của `o`.
- So khớp tên phải chuẩn hóa tiếng Việt như ở mục 7.5: NFC, chữ thường, thống nhất vị trí dấu thanh. Phải **giữ dấu**, vì "tai" và "tại" là hai từ khác nhau.

**Đo phụ, ở cấp thực thể:** lưu cho mọi thực thể trong chuỗi, dùng để phân tích lỗi.
- `vi_views`: tổng pageviews viwiki trong 12 tháng trước T₁. Lấy từ bản dump pageviews theo tháng.
- `vi_inlinks`: số liên kết tới bài từ các bài viết khác (namespace 0).
- `global_pop`: số sitelinks và pageviews trên Wikipedia tiếng Anh. Chỉ số này **tách riêng**, không trộn vào điểm tiếng Việt.
- Số bậc của thực thể trong KG không dùng làm nhãn, vì bị bài bot thổi phồng.

**Chia nhãn:**
- Gán `F`/`R` cho **mọi fact**, theo ngưỡng trung vị tính riêng trong từng loại thực thể (người, địa danh, tổ chức, tác phẩm, sự kiện...).
- Luôn lưu điểm liên tục trong `pop`.
- Không tự đặt trọng số giữa các chỉ số. Nếu cần gộp thì dùng trung bình thứ hạng (rank-average).

### 6.4. (D) Lấy mẫu chuỗi fact

**Năm ràng buộc của MINTQA:**
1. chuỗi liên thông;
2. không có vòng;
3. không là chuỗi con của chuỗi khác;
4. không có đường tắt từ thực thể đầu tới đáp án;
5. mỗi `(s, r)` chỉ có một object, tính theo rank preferred. Với VI-UPD, ràng buộc này xét tại T₂.

**Ba ràng buộc thêm cho tiếng Việt:**
- mọi thực thể trong chuỗi đều có nhãn tiếng Việt;
- đáp án cuối có ít nhất một bí danh tiếng Việt, hoặc là số hay ngày tháng;
- **mỗi thực thể xuất hiện trong tối đa k chuỗi** (gợi ý k = 5), để dữ liệu không dồn vào vài thực thể lớn như Hà Nội hay TP.HCM.

**Cách lấy mẫu:**
- Giữ câu 1-hop, khoảng 1/3 mỗi tập. Đây là mốc để tách lỗi "không biết fact" khỏi lỗi "không suy luận được nhiều bước".
- Cân bằng số câu theo số hop và nhóm nhãn. Lĩnh vực và loại thực thể chỉ báo cáo phân bố, không ép cân bằng.

**Kích thước mục tiêu:**

| Tập | 1 hop | 2 hop | 3 hop | 4 hop | Tổng |
|---|---:|---:|---:|---:|---:|
| VI-POP | 260 | 240 | 200 | 100 | ~800 |
| VI-TI | 170 | 150 | 110 | 70 | ~500 |
| VI-UPD | 150 | 100 | 50 | — | ~300 |

Nếu nguồn tri thức mới không đủ, giảm VI-TI trước và giữ VI-UPD. Trong mỗi tập, cắt câu 4-hop trước. Mọi điều chỉnh phải báo cáo với giáo viên hướng dẫn (GVHD).

### 6.5. (E) Sinh câu hỏi

- Dùng một LLM mạnh, viết tiếng Việt tốt. Ghi tên và phiên bản mô hình vào `gen.model`.
- Mỗi số hop có 1–2 ví dụ mẫu viết tay bằng tiếng Việt tự nhiên.
- **Tự kiểm tra như MINTQA:**
  - Đưa ngữ cảnh nguồn cho LLM trả lời câu vừa sinh. Chỉ giữ câu cho ra đúng đáp án (so khớp sau chuẩn hóa ở mục 7.5).
  - Nếu sai, sinh lại, tối đa 3 lần.
  - Câu hỏi con cũng sinh và kiểm tra theo cách này. Câu hỏi chính chỉ được giữ khi mọi câu hỏi con đều đạt.
- **Kiểm tra thêm:**
  - câu hỏi không chứa sẵn đáp án hay thực thể trung gian;
  - câu không mơ hồ về thời điểm.
- Dùng một mô hình khác kiểm tra chéo trên một mẫu ngẫu nhiên, để giảm thiên lệch do chỉ dùng một mô hình sinh.

### 6.6. (F) Người kiểm tra

- Lấy ngẫu nhiên 300 câu, phân tầng theo tập và số hop. Hai người chấm độc lập, tính hệ số đồng thuận Cohen's κ.
- **Tiêu chí chấm:**
  1. fact có đúng không;
  2. nhãn thời gian có đúng không (với VI-UPD: đáp án cũ và đáp án mới có đúng không);
  3. câu hỏi có tự nhiên và không mơ hồ không;
  4. đáp án có duy nhất không.
- Không nhờ người chấm đánh giá "thực thể này có phổ biến không". Nhãn độ phổ biến được kiểm chứng bằng dữ liệu (mục 9).
- **Yêu cầu đạt:** κ ≥ 0,6 và tỷ lệ câu lỗi < 10%. Nếu không đạt, sửa pipeline rồi lấy mẫu chấm lại.

---

## 7. Thiết lập đánh giá

### 7.1. Mô hình (4–5 mô hình)

| Nhóm | Gợi ý |
|---|---|
| Đa ngữ, cùng họ khác kích thước | Họ Qwen, ví dụ bản ~7B và bản ≥14B |
| Đa ngữ khác họ | Llama ~8B hoặc Gemma ~9B |
| Hướng tiếng Việt / Đông Nam Á | Một trong SeaLLM, Sailor, Vistral **[cần kiểm tra phiên bản mới nhất]** |
| Mô hình đóng (qua API) | 1 mô hình. Chỉ chạy closed-book và RAG trực tiếp; báo cáo riêng |

Chạy với temperature = 0. Có thể suy luận bằng vLLM.

### 7.2. Corpus truy hồi

- **Bắt buộc:** các câu tuyến tính hóa từ KG bằng template tiếng Việt, chính là trường `facts`. Corpus này giúp so sánh được với MINTQA.
- **Tùy chọn:** đoạn văn viwiki thật tại T₂, cộng thêm câu tuyến tính hóa cho các fact mới chưa có trong viwiki.

### 7.3. Bộ truy hồi (3 bộ)

| Loại | Lựa chọn |
|---|---|
| Sparse | BM25 sau khi tách từ tiếng Việt (pyvi / underthesea). So sánh thêm với BM25 theo âm tiết |
| Dense đa ngữ | BGE-M3 |
| Dense riêng cho tiếng Việt | Ví dụ `bkai-foundation-models/vietnamese-bi-encoder` **[cần kiểm tra]** |
| Oracle | Đoạn văn vàng |

Mỗi truy vấn lấy top-5 đoạn.

### 7.4. Chiến lược trả lời

1. **Closed-book:** chỉ dùng kiến thức tham số.
2. **RAG trực tiếp:** truy hồi theo câu hỏi chính.
3. **DTR:** phân rã câu hỏi rồi truy hồi theo từng bước (kiểu IRCoT), tối đa 5 vòng. Prompt viết bằng tiếng Việt, dựa trên prompt của bài gốc.
4. **Oracle:** câu hỏi con vàng + đoạn văn vàng, để đo giới hạn trên.
5. *(Tùy chọn)* **DDR:** mô hình tự quyết định khi nào truy hồi, dựa trên độ tự tin.

### 7.5. Độ đo

So khớp chuỗi đơn giản như bài gốc **không đủ cho tiếng Việt**. Trước khi so khớp cần chuẩn hóa:
- chuẩn Unicode NFC;
- thống nhất vị trí dấu thanh ("hòa" và "hoà", "thúy" và "thuý" là một);
- bỏ dấu câu và các tiền tố như "tỉnh", "thành phố", "huyện", "năm";
- chuẩn hóa số và ngày tháng;
- so với cả `answer` và `answer_aliases`.

**Các độ đo cần báo cáo:**
- **Acc (chính):** so khớp sau chuẩn hóa.
- **Acc LLM-judge:** chạy trên các câu mà so khớp chuỗi trả lời sai. Báo cáo độ đồng thuận giữa LLM-judge và người chấm trên khoảng 200 câu.
- **VI-UPD:** chia câu trả lời thành ba loại: **đúng giá trị mới / theo giá trị cũ / khác**.
- **DTR:** số câu hỏi con trung bình và số lần truy hồi trung bình.

---

## 8. Phân tích cần có

1. Accuracy theo số hop, tách riêng VI-POP và VI-TI (tương ứng Figure 5 của bài gốc).
2. Accuracy theo tỷ lệ fact phổ biến hoặc fact cũ trong chuỗi (tương ứng Figure 6), để kiểm tra lại phát hiện "nhóm hỗn hợp là khó nhất".
3. So sánh 3 bộ truy hồi, gồm cả BM25 có và không tách từ.
4. So sánh RAG trực tiếp với DTR theo kích thước mô hình.
5. **VI-UPD:** tỷ lệ trả lời theo giá trị cũ khi không có và khi có ngữ cảnh truy hồi, chia theo loại thay đổi (hành chính hay nhân sự).
6. Phân tích lỗi trên khoảng 100 câu sai, phân loại theo: phân rã sai, truy hồi sai, tổng hợp sai, lỗi chuẩn hóa đáp án.

---

## 9. Kiểm chứng định nghĩa nhãn

Phần này **bắt buộc**. Đây là thứ làm cho benchmark đáng tin.

| Kiểm tra | Cách làm | Kết quả mong đợi |
|---|---|---|
| Độ phổ biến có ý nghĩa | Vẽ accuracy closed-book trên câu 1-hop theo phân vị popularity (cách làm của PopQA) | Accuracy tăng gần như đơn điệu theo popularity |
| Nhãn New có ý nghĩa | So accuracy giữa Old và New ở câu 1-hop, cho từng mô hình | New thấp hơn rõ rệt |
| Nhãn Updated có ý nghĩa | Tỷ lệ trả lời theo giá trị cũ ở chế độ closed-book | Cao hơn rõ rệt ở mô hình có cutoff trước ngày hiệu lực |
| Độ nhạy theo ngưỡng | Chạy lại các kết luận chính chỉ trên những câu có mọi fact nằm ở top/bottom 20% và 30% | Xu hướng không đảo chiều |
| Độ nhạy theo định nghĩa | So kết quả khi dùng `fact_pop`, `vi_views` và `global_pop` | Chỉ ra kết luận nào đứng vững với mọi định nghĩa |
| Tương quan giữa các chỉ số | Hệ số Spearman giữa các chỉ số popularity | Chỉ ra chỉ số nào bị bài bot làm nhiễu |
| Chất lượng câu hỏi | Người kiểm tra (mục 6.6) | κ ≥ 0,6; tỷ lệ câu lỗi < 10% |

---

## 10. Yêu cầu kỹ thuật và tái lập

- **Quản lý mã nguồn bằng git.** Commit thường xuyên. Không commit khóa API hay dữ liệu cá nhân của người chấm.
- **Cấu hình tách khỏi code:** T₁, T₂, danh sách quan hệ, ngưỡng, seed ngẫu nhiên và tên mô hình đặt trong một file cấu hình. Mỗi lần chạy lưu lại cấu hình đã dùng.
- **Lưu nguyên phản hồi API** (Wikidata, Wikipedia, LLM) vào cache, ghi thời điểm truy xuất. Như vậy chạy lại được mà không phải gọi lại API, và kiểm tra lại được khi có nghi vấn.
- **Mã hóa:** mọi file văn bản ghi bằng UTF-8. Trên Windows, ghi file bằng Python với `encoding="utf-8"`, không dùng `Set-Content` của PowerShell 5.1, vì lệnh này làm hỏng chữ tiếng Việt có dấu.
- **Có test tự động** cho các phần dễ sai: chuẩn hóa tiếng Việt, gán nhãn thời gian, các ràng buộc chuỗi và kiểm tra định dạng ở mục 5.3.
- **Thống kê kèm dữ liệu:** số câu theo tập, hop và nhãn; số quan hệ; tỷ lệ bị loại ở từng bước và lý do bị loại. Bảng thống kê này tương ứng Bảng 2 của bài gốc.

---

## 11. Kế hoạch thời gian (khoảng 20 tuần)

| Tuần | Công việc | Sản phẩm nộp GVHD |
|---|---|---|
| 1–2 | Đọc kỹ MINTQA; tải và thống kê lại dữ liệu gốc (mục 4); khảo sát benchmark QA tiếng Việt; chốt danh sách mô hình và cutoff | Related work nháp; bảng mô hình và cutoff; đề xuất T₁ |
| 3–4 | **Khảo sát thử:** (a) lấy khoảng 1.000 thực thể, tính đủ các chỉ số popularity, đo tương quan, ước lượng tỷ lệ bài bot; (b) **đếm số fact New và Updated** lấy được từ từng nguồn ở mục 6.2 | **Báo cáo khảo sát** → GVHD chốt định nghĩa popularity và kích thước VI-TI / VI-UPD |
| 5–7 | (A)(B)(C): trích fact, nhãn thời gian (kể cả từ văn bản chính thức), độ phổ biến; viết template tuyến tín h hóa tiếng Việt | Bảng fact có nhãn + thống kê |
| 8–9 | (D)(E): lấy mẫu chuỗi, sinh và kiểm tra câu hỏi; script xuất dữ liệu kèm kiểm tra định dạng | Dữ liệu v0 + 50 câu mẫu để GVHD xem |
| 10–11 | (F): người kiểm tra; sửa pipeline; chốt bản v1 | Dữ liệu v1 + báo cáo người kiểm tra + thống kê |
| 12–15 | Thí nghiệm RQ1–RQ3: closed-book, RAG trực tiếp, DTR, Oracle | Bảng và biểu đồ chính |
| 16–17 | RQ4 (VI-UPD); kiểm chứng nhãn (mục 9) | Phân tích bổ sung |
| 18 | *(Tùy chọn)* RQ5 hoặc RQ6 | — |
| 19–20 | Viết khóa luận, phân tích lỗi, chuẩn bị bảo vệ | Bản thảo hoàn chỉnh |

Nếu chậm tiến độ, cắt theo thứ tự: RQ5/RQ6 → DDR → corpus viwiki thật → câu 4-hop → mô hình đóng. **Không cắt** mục 9 (kiểm chứng nhãn) và tập VI-UPD.

---

## 12. Rủi ro và cách xử lý

| Rủi ro | Cách xử lý |
|---|---|
| Quá ít fact New | Khai thác đủ các nguồn ở mục 6.2. Nếu vẫn thiếu, giảm VI-TI và báo cáo rõ số lượng |
| Wikidata chưa cập nhật kịp sau sáp nhập hành chính, hoặc cập nhật không nhất quán | Dùng nghị quyết làm nguồn chuẩn; ghi `label_source`; nếu kịp thời gian thì người kiểm tra toàn bộ VI-UPD |
| Không tải được dump Wikidata cũ | Dựng lại trạng thái tại T₁ từ lịch sử revision (mục 6.1) |
| Dump quá lớn | Xử lý dạng stream từng dòng, lọc ngay theo sitelink viwiki; không nạp cả dump vào bộ nhớ |
| Dữ liệu dồn vào vài thực thể lớn | Giới hạn số chuỗi trên mỗi thực thể (mục 6.4) |
| Thiếu nhãn tiếng Việt cho thực thể mới | Chấp nhận mất dữ liệu và báo cáo tỷ lệ. Nếu dùng LLM để phiên âm hay dịch tên thì phải gắn cờ |
| Tập VI-UPD đã bị mô hình mới học | Vẫn có giá trị: đo xem giá trị cũ (xuất hiện nhiều trên web) có lấn át giá trị mới không |
| Chi phí API sinh câu hỏi | Ước lượng chi phí trên 100 câu trước; dùng batch API nếu có |
| GPU không đủ cho mô hình từ 14B | Dùng bản lượng tử hóa (AWQ/GPTQ), hoặc chỉ chạy closed-book và RAG trực tiếp cho mô hình lớn |
| So khớp đáp án sai nhiều | Mở rộng `answer_aliases`; dùng LLM-judge; báo cáo cả hai độ đo |

---

## 13. Gợi ý cấu trúc khóa luận

1. **Mở đầu:** vấn đề, câu hỏi nghiên cứu, đóng góp.
2. **Cơ sở lý thuyết và nghiên cứu liên quan:**
   - LLM và RAG;
   - QA đa bước (HotpotQA, MuSiQue, 2WikiMultiHopQA);
   - tri thức long-tail (PopQA, WiTQA, Head-to-Tail);
   - tri thức theo thời gian và cập nhật tri thức (FreshQA, MINTQA);
   - QA tiếng Việt (UIT-ViQuAD... **[cần khảo sát bổ sung]**).
3. **Xây dựng MINTQA-VI:** định nghĩa nhãn, nguồn tri thức mới và tri thức cập nhật, pipeline, định dạng, thống kê, kiểm chứng nhãn.
4. **Thiết lập thực nghiệm:** mô hình, corpus, bộ truy hồi, chiến lược trả lời, độ đo.
5. **Kết quả và phân tích:** theo từng RQ, có mục riêng cho VI-UPD.
6. **Kết luận, hạn chế, hướng phát triển.**

---

## 14. Tài liệu tham khảo chính

- He et al. (2026). MINTQA. ACL 2026. https://aclanthology.org/2026.acl-long.18
- Mallen et al. (2023). *When Not to Trust Language Models* (PopQA). ACL.
- Maekawa et al. (2024). *Retrieval Helps or Hurts?* (WiTQA). NAACL.
- Sun et al. (2024). *Head-to-Tail*. NAACL.
- Vu et al. (2024). *FreshLLMs* (FreshQA). Findings of ACL.
- Trivedi et al. (2023). *IRCoT: Interleaving Retrieval with Chain-of-Thought*. ACL.
- Jeong et al. (2024). *Adaptive-RAG*. NAACL.
- Ho et al. (2020). *2WikiMultiHopQA*. COLING.
- Trivedi et al. (2022). *MuSiQue*. TACL.

---

## Phụ lục A (tùy chọn): Tập xuyên ngôn ngữ VI-XL (RQ5)

- Lấy khoảng 300 chuỗi fact từ VI-POP. Với mỗi chuỗi, sinh câu hỏi bằng cả tiếng Việt và tiếng Anh, dùng cùng một quy trình (mục 6.5).
- So accuracy giữa hai ngôn ngữ, chia theo hai nhóm fact:
  - phổ biến ở Việt Nam nhưng ít gặp toàn cầu (`fact_pop` cao, `global_pop` thấp);
  - ngược lại.

## Phụ lục B (tùy chọn): Bộ quyết định truy hồi theo loại tri thức (RQ6)

- **Ý tưởng:** cho từng câu hỏi con, huấn luyện một bộ phân loại nhẹ (logistic regression hoặc gradient boosting) dự đoán "mô hình có trả lời đúng mà không cần truy hồi không". Chỉ truy hồi khi bộ phân loại dự đoán là không.
- **Đặc trưng:** điểm popularity; thực thể có ở T₁ không; ngày tạo bài; độ tự tin của LLM (log-prob, hoặc độ nhất quán qua vài lần lấy mẫu).
- **Nhãn:** đúng hay sai ở chế độ closed-book. Nhãn này có sẵn từ thí nghiệm RQ1, không cần gán tay.
- **Chia train/test theo thực thể** để tránh rò rỉ dữ liệu.
- **So sánh với:** luôn truy hồi, không bao giờ truy hồi, DDR, và Adaptive-RAG nếu kịp.
- **Độ đo:** vẽ đường đánh đổi giữa accuracy và số lần truy hồi.
