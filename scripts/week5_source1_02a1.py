"""Conservative queue triage; classifications are provisional, not legal review."""
import csv, json, re, hashlib, argparse
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'data/week5'
OLD=BASE/'runs/prompt02a_20261208'

def key(r): return (r['resolution'],str(r['clause']))
def classify(q, subject=''):
 s=' '.join(q.casefold().split()); labels=[]; why=[]
 partial='một phần' in s and bool(re.search(r'một phần.{0,100}(diện tích|dân số)',s))
 rem=bool(re.search(r'phần còn lại của\s+(?:xã|phường|thị trấn)',s))
 rename=bool(re.match(r'đổi tên\s+(?:xã|phường|thị trấn)',s))
 whole=bool(re.search(r'sắp xếp toàn bộ.{0,100}của\s+',s))
 if whole and not partial and not rem: labels.append('A'); why.append('Cấu trúc sắp xếp toàn bộ, không thấy chỉ dấu chia phần')
 if partial: labels.append('B'); why.append('Có cụm một phần gắn với diện tích hoặc dân số')
 if rem: labels.append('C'); why.append('Có phần còn lại của đơn vị hành chính')
 if rename: labels.append('D'); why.append('Câu quy định đổi tên')
 if (partial and rem) or s.count('một phần')+s.count('phần còn lại')>1: labels.append('E'); why.append('Có nhiều phạm vi điều chỉnh trong cùng khoản')
 if not re.search(r'\bthành\b',s) or (not subject and not rename): labels.append('F'); why.append('Thiếu cấu trúc đích hoặc chưa xác định được đơn vị đích trong dữ liệu cũ')
 if not labels: labels=['H']; why=['Chưa nhận diện chắc chắn cấu trúc từ bản trích']
 return labels,why

def build():
 reviews=[json.loads(x) for x in (OLD/'clause_review.jsonl').read_text(encoding='utf8').splitlines()]
 with (BASE/'work/source1_clauses.csv').open(encoding='utf-8-sig',newline='') as f: clauses={key(r):r for r in csv.DictReader(f)}
 queue=[r for r in reviews if r['status']=='needs_review']; assert len(reviews)==581 and len(queue)==574 and len({key(r) for r in queue})==574
 rows=[]
 for r in queue:
  c=clauses[key(r)]; labels,why=classify(r['quote'],c['subject_candidate'])
  rows.append({'clause_id':f"{r['resolution']}-1-{int(r['clause']):03d}",'resolution_number':r['resolution'],'province':c['province'],'article':1,'clause':int(r['clause']),'extracted_text':r['quote'],'classification':labels,'classification_basis':why,'previous_parser_reason':r['reason'],'previous_input_reason':r['old_reason'],'automatic_extractability':'not_safe_without_review','risk':'high','source_verification_status':'source_unverified','classification_status':'provisional_machine_triage','pdf_path':str((OLD/'signed_resolutions'/f"{r['resolution']}.pdf").relative_to(ROOT))})
 rows.sort(key=lambda r:(int(r['resolution_number']),r['clause']))
 lookup={(r['resolution_number'],r['clause']):r for r in rows}
 chosen=[]; used=set()
 def take(r,reason):
  if r['clause_id'] not in used: chosen.append((r,reason)); used.add(r['clause_id']); return True
  return False
 for k in [('1660',96),('1671',120)]:take(lookup[k],'rename')
 for r in rows:
  if len(chosen)>=22:break
  if set(r['classification'])&{'B','C'}:take(r,'partial_or_remainder')
 for r in rows:
  if len(chosen)>=40:break
  if next(x for x in queue if x['resolution']==r['resolution_number'] and int(x['clause'])==r['clause'])['old_reason'] in ('complex_clause','needs_context_review'):take(r,'complex_or_extraction')
 for n,num in [('1656',4),('1669',3),('1685',3)]:
  local=0
  for r in rows:
   if r['resolution_number']==n and take(r,'large_city'):
    local+=1
    if local==num:break
  assert local==num
 assert len(chosen)==50 and len(used)==50
 return rows,chosen

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--preview',action='store_true');ap.add_argument('--run-id');a=ap.parse_args()
 rows,chosen=build()
 print(json.dumps({'counts':dict(Counter(c for r in rows for c in r['classification'])),'ids':[(r['clause_id'],r['province'],group) for r,group in chosen]},ensure_ascii=False))
 if a.preview:return
 if not a.run_id or not re.fullmatch(r'[A-Za-z0-9_-]+',a.run_id):raise ValueError('invalid run id')
 run=BASE/'runs'/a.run_id;run.mkdir(exist_ok=False)
 manual={('1660',96):(7,'Đổi tên xã Krông Na thành xã Buôn Đôn.'),('1671',120):(8,'Đổi tên xã Bà Gia thành xã Đạ Huoai 3.')}
 batch=[]
 for r,group in chosen:
  entry={k:r[k] for k in ('clause_id','resolution_number','province','article','clause','pdf_path','extracted_text')}; entry['selection_group']=group
  result=manual.get((r['resolution_number'],r['clause']))
  entry.update({'pdf_page':result[0] if result else None,'source_quote':result[1] if result else None,'source_verification_status':'source_verified' if result else 'source_unverified','verification_note':'Đã đọc trực tiếp trang ảnh nghị quyết; khoản chỉ nêu đổi tên, chưa có căn cứ quan hệ hình thành từ.' if result else 'Chưa xác định/đối chiếu trực tiếp trang ảnh; bản text cũ không đủ bằng chứng.','extraction_status':'blocked_rename_identity' if result else 'pending_direct_pdf_review','fact_ids':[]})
  batch.append(entry)
  if result:r['source_verification_status']='source_verified'
 inputs=[OLD/'clause_review.jsonl',OLD/'source1_candidates.jsonl',OLD/'manifest_02a.json',OLD/'official_legal_sources.json',BASE/'work/source1_clauses.csv',BASE/'work/source1_origin_unresolved.csv',ROOT/'scripts/week5_source1_02a.py',ROOT/'MINTQA-VI - tuần 5.pdf']+sorted((OLD/'signed_resolutions').glob('*.pdf'))
 hashes={str(p.relative_to(ROOT)):digest(p) for p in inputs}
 for name,data in [('queue_classification.jsonl',rows),('batch50_review.jsonl',batch)]:
  with (run/name).open('x',encoding='utf8',newline='\n') as f:
   for r in data:f.write(json.dumps(r,ensure_ascii=False)+'\n')
 meta={'input_sha256':hashes,'input_counts':{'clauses_total':581,'extracted_before':7,'queue':574},'class_counts_overlapping':dict(Counter(c for r in rows for c in r['classification'])),'selection_ids':[r['clause_id'] for r in batch],'selection_method':'2 rename; first 20 B/C; first 18 old complex/context not selected; 4 Hanoi, 3 Hai Phong, 3 HCMC, each sorted by resolution/clause and deduplicated','source_directly_verified':2,'source_unverified':48,'new_facts':0,'duplicates_found':0,'scope_note':'0 extracted: no fact comparison performed; duplicate detection not applicable. Machine classifications provisional; no assertion all contents manually reviewed.'}
 with (run/'manifest_02a1.json').open('x',encoding='utf8') as f:json.dump(meta,f,ensure_ascii=False,indent=2)
 assert all(digest(ROOT/p)==h for p,h in hashes.items())
if __name__=='__main__':main()
