"""Extract province merger statements for manual temporal and identity review."""
import csv,re
from pathlib import Path
p=Path('data/week5'); s=(p/'source2/202_2025_QH15.txt').read_text(encoding='utf8')
chunks=list(re.finditer(r'(?m)^(\d{1,2})\.\s*Sắp xếp toàn bộ diện tích tự nhiên',s))
rows=[]
for i,m in enumerate(chunks):
 text=s[m.start():chunks[i+1].start() if i+1<len(chunks) else len(s)]
 text=' '.join(text.split()); first=text.split('. Sau khi sắp xếp')[0]
 match=re.search(r'của (.+?) thành (tỉnh|thành phố) mới có tên gọi là\s*(.+?)\s*\.?$',first,re.I)
 if not match: print('UNPARSED',m.group(1),first[:400]); continue
 old,kind,new=match.groups(); new=new.strip()
 if not re.match(r'^(tỉnh|thành phố)\s',new,re.I): new=kind+' '+new
 olds=re.split(r',\s*|\s+và\s+',old)
 rows.append({'clause':m.group(1),'new':new,'old_units':' | '.join(olds),'old_count':len(olds),'quote':first,'url':'https://baochinhphu.vn/nghi-quyet-cua-quoc-hoi-ve-sap-xep-don-vi-hanh-chinh-cap-tinh-102250612191145158.htm','passed_date':'2025-06-12','effective_date':'2025-06-12','operation_date':'2025-07-01','status':'candidate_unverified'})
out=p/'work/source2_mergers.csv'
with out.open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
print('mergers',len(rows),'old-unit relations',sum(x['old_count'] for x in rows))

