"""Extract source clauses, retaining unresolved cases for manual fact review."""
import csv,json,re,unicodedata
from pathlib import Path
P=Path('data/week5'); src=P/'source1'; out=P/'work'; out.mkdir(parents=True,exist_ok=True)
manifest=json.loads((src/'manifest.json').read_text(encoding='utf8'))
provinces=['An Giang','Cà Mau','Hà Nội','Cao Bằng','Bắc Ninh','Đà Nẵng','Đắk Lắk','Điện Biên','Đồng Nai','Đồng Tháp','Gia Lai','Hà Tĩnh','Hưng Yên','Khánh Hòa','Cần Thơ','Hải Phòng','Lai Châu','Lâm Đồng','Lạng Sơn','Lào Cai','Ninh Bình','Huế','Phú Thọ','Quảng Ngãi','Nghệ An','Quảng Ninh','Quảng Trị','Sơn La','Tây Ninh','Thái Nguyên','Tuyên Quang','Thành phố Hồ Chí Minh','Thanh Hóa','Vĩnh Long']
# Reviewed against the corresponding quoted clauses; two rename clauses stay separate.
manual_subjects = {
 ('1655','38'):'xã Ninh Thạnh Lợi',
 ('1657','1'):'xã Quảng Lâm', ('1657','2'):'xã Nam Quang',
 ('1657','3'):'xã Lý Bôn', ('1657','4'):'xã Bảo Lâm',
 ('1657','5'):'xã Yên Thổ', ('1657','6'):'xã Sơn Lộ',
 ('1657','7'):'xã Hưng Đạo', ('1657','8'):'xã Bảo Lạc',
 ('1669','10'):'phường Ngô Quyền', ('1669','35'):'phường Chí Linh',
 ('1683','9'):'xã Bình Thành', ('1684','7'):'xã Thượng Nông',
 ('1684','8'):'xã Hồng Thái', ('1687','6'):'xã Long Hồ',
 ('1687','7'):'xã Phú Quới', ('1687','13'):'xã Hiếu Phụng',
 ('1687','14'):'xã Hiếu Thành',
}
rows=[]
for item,province in zip(manifest,provinces):
 n=item['resolution']; text=unicodedata.normalize('NFC',(src/f'{n}.txt').read_text(encoding='utf8'))
 start=re.search(r'Điều\s*1\s*[.:]',text,re.I); end=re.search(r'Điều\s*2\s*[.:]',text[start.end():],re.I) if start else None
 if not start or not end: print('MISSING ARTICLE',n); continue
 body=text[start.end():start.end()+end.start()]
 clauses=list(re.finditer(r'(?m)^[ \t]*(\d{1,3})[ \t]*\.\s*(?=(?:Sắp\s*xếp|Nhập|Đổi tên|Sau khi sắp xếp))',body))
 for i,m in enumerate(clauses):
  clause=' '.join(body[m.end():clauses[i+1].start() if i+1<len(clauses) else len(body)].split())
  if re.match(r'(?i)sau khi sắp xếp',clause): continue
  match=re.search(r'(?i)thành\s+(?:đơn vị hành chính cấp xã\s+)?(?:xã|phường|thị trấn|đặc khu)(?:\s+mới)?\s+có\s+tên\s+gọi\s+là\s+(xã|phường|thị trấn|đặc khu)\s+(.+?)(?:\s*\.|;|$)',clause)
  subject=(match.group(1)+' '+match.group(2)).strip() if match else manual_subjects.get((n,m.group(1)),'')
  rows.append({'resolution':n,'clause':m.group(1),'province':province,'subject_candidate':subject,'quote':clause,'url':item['url'],'partial_area':bool(re.search(r'một phần|phần còn lại',clause,re.I)),'status':'unreviewed' if subject else 'needs_manual_extraction'})
with (out/'source1_clauses.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
from collections import Counter
print('clauses',len(rows),'subject parsed',sum(bool(x['subject_candidate']) for x in rows),'manual',sum(not x['subject_candidate'] for x in rows),'partial',sum(x['partial_area'] for x in rows))
print('by resolution',dict(Counter(x['resolution'] for x in rows)))




