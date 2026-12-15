import json,re,collections,unicodedata
from pathlib import Path
p=Path('data/week5')
a=[json.loads(x) for x in (p/'work/task1_semantic_scan_20261213/classifications.jsonl').read_text(encoding='utf8').splitlines()]
f=[json.loads(x) for x in (p/'delivery_current/candidate_facts_20_fields.jsonl').read_text(encoding='utf8').splitlines()]
def n(s):
 s=re.sub(r'\s*\([^)]*\)','',str(s or '')).casefold()
 s=unicodedata.normalize('NFD',s).replace('đ','d')
 return ' '.join(''.join(c for c in s if unicodedata.category(c)!='Mn').split())
idx=collections.defaultdict(list)
for x in f:
 if x.get('relation')!='hình thành từ':continue
 m=re.match(r'(?:S1-)?(16\d\d)-(?:1-)?(\d{3})-',x['fact_id'],re.I)
 if m:idx[(m[1],int(m[2]),n(x['subject']),n(x['object']))].append(x['fact_id'])
out=[]
for x in a:
 if x.get('classification')!='UNRESOLVED':continue
 key=(str(x['resolution']),int(x['clause']),n(x['subject_candidate']),n(x['object_candidate']))
 y={'resolution':key[0],'clause':key[1],'subject':x['subject_candidate'],'object':x['object_candidate'],'scope':x['scope_candidate'],'gazette':x['official_gazette_file'],'same_clause_name_matches':idx.get(key,[]),'status':'UNRESOLVED','reason':'Cần xác minh tên và phạm vi đối tượng trên bản ký số; xác định đơn vị cũ cùng tên và so ngữ nghĩa candidate cùng khoản.'}
 if y['same_clause_name_matches']:y['reason']='Có candidate cùng số nghị quyết/khoản và tên sau chuẩn hóa; cần kiểm tra danh tính pháp lý và phạm vi một phần/toàn bộ trước khi kết luận trùng.'
 out.append(y)
d=p/'work/task1_bulk_source1_20261213';d.mkdir(exist_ok=True)
(d/'unresolved_specific.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in out),encoding='utf8')
print('count',len(out),'same_clause',sum(bool(x['same_clause_name_matches']) for x in out))
for x in out:
 if x['same_clause_name_matches']:print(x)
