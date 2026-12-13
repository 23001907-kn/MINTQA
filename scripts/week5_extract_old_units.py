"""Extract a conservative subset of old-unit relations; retain rejected clauses for review."""
import csv,re,unicodedata
from pathlib import Path
p=Path('data/week5/work')
with (p/'source1_clauses.csv').open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
facts=[]; unresolved=[]
for r in rows:
 q=unicodedata.normalize('NFC',r['quote']); subject=r['subject_candidate']; reason=''
 if not subject: reason='unresolved_subject_or_rename'
 elif re.search(r'một phần|phần còn lại|đổi tên',q,re.I): reason='partial_or_rename'
 else:
  m=re.match(r'^Sắp\s*xếp toàn bộ diện tích tự nhiên,\s*quy mô dân số của (?:các\s+)?(xã|phường|thị trấn)\s+(.+?)\s+thành\s+(?:xã|phường|đặc khu)',q,re.I)
  if not m: reason='complex_clause'
  else:
   kind,raw=m.groups()
   if re.search(r'\b(?:diện tích|dân số|sau khi|điều chỉnh)\b',raw,re.I) or re.search(r'\w+và\s+(?:các|xã|phường|thị trấn)|(?:xã|phường|trấn)[A-ZÀ-Ỹ]',raw): reason='needs_context_review'
   else:
    chunks=re.split(r'\s*,\s*(?![^()]*\))|\s+và\s+(?![^()]*\))',raw)
    parsed=[]; current=kind
    for part in chunks:
     part=re.sub(r'^các\s+', '', part.strip(), flags=re.I); typ=re.match(r'^(xã|phường|thị trấn)\s+',part,re.I)
     if typ: current=typ.group(1);part=part[typ.end():]
     if not part or part.count('(')!=part.count(')') or re.search(r'\b(?:của|quy định|toàn bộ)\b',part,re.I): reason='ambiguous_segment'; break
     parsed.append(current+' '+part)
    if not reason:
     for i,old in enumerate(parsed,1):
      facts.append({'fact_id':f"S1-{r['resolution']}-{int(r['clause']):03d}-origin-{i}",'source_id':'1','domain':'hành chính','label':'New_candidate','subject':subject+' ('+r['province']+', mới 2025)','subject_qid':'','relation':'hình thành từ','object':old+' (trước sắp xếp; cần định danh)','object_qid':'','effective_date':'2025-06-16','operation_date':'2025-07-01','passed_date':'2025-06-16','doc_url':r['url'],'quote':q,'check_result':'not_checked','extraction':'conservative_machine_candidate'})
 if reason: unresolved.append({'resolution':r['resolution'],'clause':r['clause'],'reason':reason,'quote':q,'doc_url':r['url']})
for name,data in [('source1_origin_candidates.csv',facts),('source1_origin_unresolved.csv',unresolved)]:
 with (p/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=data[0].keys());w.writeheader();w.writerows(data)
print('old-unit candidate relations',len(facts),'covered clauses',len({(x['fact_id'].split('-')[1],x['fact_id'].split('-')[2]) for x in facts}),'unresolved clauses',len(unresolved),'total clauses',len(rows))


