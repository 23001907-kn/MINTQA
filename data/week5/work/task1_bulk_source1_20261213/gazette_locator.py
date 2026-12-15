import json,re,hashlib,collections,unicodedata
from pathlib import Path
import fitz
p=Path('data/week5/work/source1_batch_stage_20261213_v2')
a=[json.loads(x) for x in Path('data/week5/work/task1_semantic_scan_20261213/classifications.jsonl').read_text(encoding='utf8').splitlines() if json.loads(x)['classification']=='UNRESOLVED']
def n(s):return ' '.join(unicodedata.normalize('NFC',str(s or '')).casefold().split())
docs={}
for filename in sorted(set(x['official_gazette_file'] for x in a)):
 d=fitz.open(p/filename)
 docs[filename]=[n(page.get_text()) for page in d]
out=[]
for x in a:
 pages=docs[x['official_gazette_file']]
 quote=n(x['official_clause_text'])
 head=quote[:120]
 exact=[i+1 for i,t in enumerate(pages) if quote in t]
 prefix=[i+1 for i,t in enumerate(pages) if head in t]
 subject=n(x['subject_candidate']);obj=n(x['object_candidate'])
 tokens=n(re.sub(r'^(xã|phường|thị trấn)\s+','',x['object_candidate'],flags=re.I))
 o={'resolution':x['resolution'],'clause':x['clause'],'subject':x['subject_candidate'],'object':x['object_candidate'],'scope_candidate':x['scope_candidate'],'gazette_file':str(p/x['official_gazette_file']),'gazette_sha256':x['official_gazette_pdf_sha256'],'gazette_pages_full_quote':exact,'gazette_pages_prefix':prefix,'subject_literal_in_clause':subject in quote,'object_typed_literal_in_clause':obj in quote,'object_name_literal_in_clause':tokens in quote,'same_name_existing_candidates':x['scan_matching_ids'],'clause_text':x['official_clause_text'],'status':'UNRESOLVED','missing_evidence':[]}
 if not exact:o['missing_evidence'].append('Cần đối chiếu nguyên văn khoản với trang Công báo do khoản có thể vắt qua trang hoặc khác dấu.')
 if not o['object_typed_literal_in_clause']:o['missing_evidence'].append('Tên có loại đơn vị không xuất hiện nguyên chuỗi: phải xác định loại đơn vị trong danh sách chung, không suy đoán.')
 if not o['subject_literal_in_clause']:o['missing_evidence'].append('Chủ thể không khớp nguyên chuỗi với khoản; phải xác minh tên và loại đơn vị mới.')
 o['missing_evidence'].append('Xác minh khoản trên nghị quyết ký số, phạm vi đóng góp và danh tính địa phương cũ/mới.')
 if x['scan_matching_ids']:o['missing_evidence'].append('Đối chiếu danh tính và phạm vi của candidate cùng tên '+', '.join(x['scan_matching_ids'])+'.')
 else:o['missing_evidence'].append('Xác minh không có candidate cùng quan hệ và cùng thực thể, bao gồm alias hoặc định danh khác.')
 out.append(o)
dest=Path('data/week5/work/task1_bulk_source1_20261213')
(dest/'gazette_locator.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in out),encoding='utf8')
print('records',len(out),'full_quote_on_page',sum(bool(x['gazette_pages_full_quote']) for x in out),'prefix_on_page',sum(bool(x['gazette_pages_prefix']) for x in out),'subject_literal',sum(x['subject_literal_in_clause'] for x in out),'object_typed_literal',sum(x['object_typed_literal_in_clause'] for x in out),'object_bare_literal',sum(x['object_name_literal_in_clause'] for x in out))
