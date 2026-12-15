import json,collections,pathlib,math,hashlib
P=pathlib.Path('data/week5/runs/evidence_resolution_20261212');BASE=pathlib.Path('data/week5/runs/week5_completion_20261212')
def load(p):
 with p.open(encoding='utf8') as f:return [json.loads(x) for x in f if x.strip()]
rows=load(P/'sample_reviews_updated.jsonl');facts=load(BASE/'candidate_facts.jsonl')
def wilson(p,n):
 z=1.959963984540054;rate=p/n;den=1+z*z/n;mid=(rate+z*z/(2*n))/den;d=z*math.sqrt(rate*(1-rate)/n+z*z/(4*n*n))/den
 return [mid-d,mid+d]
out=[]
for sid in map(str,range(1,8)):
 r=[x for x in rows if x['source_id']==sid];c=collections.Counter(x['verdict'] for x in r);n=len(r);N=sum(sid in x['source_ids'] for x in facts);rate=c['PASS']/n if n and not c['UNVERIFIED'] else None
 out.append({'source_id':sid,'N':N,'n':n,'PASS':c['PASS'],'FAIL':c['FAIL'],'UNVERIFIED':c['UNVERIFIED'],'pass_rate':rate,'wilson95':wilson(c['PASS'],n) if rate is not None else None,'projected_yield':N*rate if rate is not None else None})
(P/'source_sample_statistics.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
progress=pathlib.Path('data/week5/TIEN_DO.md')
entry='''\n## Week 5 evidence resolution — 12/12/2026

- GATE_WEEK5_EVIDENCE_RESOLUTION = PARTIAL. Run data/week5/runs/evidence_resolution_20261212/ giữ nguyên mẫu 77 lượt, 4 ID Updated; không sửa DINH_HUONG. Verdict: 3 PASS, 0 FAIL, 74 UNVERIFIED.
- Hai verdict mới: S2-03A-UPD-QUANGNINH-CHUTICH (nguồn 5), từ quyết định ký số 1608/2129, NQ 202 khoản 24 và nguồn cổng tỉnh ngày 31/12 ở hai mốc; C3/C4/C5 PASS, một giá trị, mã tạm kèm provenance. QĐ 2122 miễn nhiệm ông Phạm Đức Ấn và QĐ 2129 phê chuẩn ông Bùi Văn Khắng cùng ngày 23/09/2025; chưa tuyên bố đã có log từng phút hết ngày hoặc mọi hoạt động phụ trách.
- S7-09B-F1-JPN2025-VENUE: C2 PASS; revision Wikidata T1 2281058729 của Q128426003 không có P276 và không có claim địa điểm cụ thể tương đương, P17 chỉ Nhật Bản; F1 ghi cuộc đua thực tế ở Suzuka Circuit Q174170 ngày 06/04/2025. Statement vắng không có nghĩa lịch địa điểm chưa công bố. Fact ngày đua vẫn UNKNOWN vì P582 của giai đoạn cuối tuần và P585 chưa phân xử ngữ nghĩa.
- Đọc PDF ký số 1668 và 1669 trang 1–2, xác nhận C4 hai lượt Long Tuyền và Lê Ích Mộc, gán VN-NEW tạm phân biệt chủ thể mới và đơn vị tiền thân. C1 PASS hai lượt Cao Bằng dựa trên nguồn Chính phủ về quyết định 1257/1259; C1 PASS Bộ Ngoại giao dựa bài Chính phủ về quyết định bổ nhiệm. Các điều kiện khác không tự nâng.
- UNKNOWN trước→sau: C1 13→10, C2 71→70, C3 5→4, C4 74→71, C5 48→47. 8 lượt/7 fact được đối chiếu độc lập trong run; không nói đã rà độc lập hết 76 lượt. Số revision Wikidata mới 0; tái sử dụng revision T1 đã lưu.
- Ghi 4 hồ sơ Updated, 60 lượt identity nguồn 1–2 với cờ những lượt chưa rà độc lập, 77 lượt mẫu, cache chứng cứ, 3 blocker và danh sách cần cô quyết định. Wilson/yield nguồn 1–5/7 NA do còn UNKNOWN; nguồn 6 1/1. Không chạy dump 2026 hoặc sửa PDF cũ; bản PDF trước chưa phản ánh verdict mới.
- Resume thực chất đọc committed_reviews.jsonl và checkpoint có khóa hash đầu vào, ghi từng dòng flush/fsync; đã chạy lại với hash sample không đổi. Không commit/push/reset/clean.
'''
s=progress.read_text(encoding='utf8'); marker='## Week 5 evidence resolution — 12/12/2026'
if marker not in s:progress.write_text(s+entry,encoding='utf8')
print(json.dumps(out,ensure_ascii=False))
