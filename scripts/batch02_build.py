"""Build Batch 02 from a bounded, manually curated source assertion file."""
from __future__ import annotations
import argparse,csv,hashlib,io,json
from collections import Counter
from pathlib import Path
from src.qa_draft import QADraft

INPUT=Path('data/expanded/batch02/curated_input.json')
BATCH01=Path('data/drafts/mintqa_vi_batch01.jsonl')
def uid(kind,text):return 'batch02:'+kind+':'+hashlib.sha256(text.encode('utf8')).hexdigest()[:24]
def jd(x):return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':'))
def make(rows):
 facts={};chains=[];samples=[]; reject=[];seen=set(); old={json.loads(x)['question'].casefold() for x in BATCH01.read_text(encoding='utf8').splitlines() if x}
 for row in rows:
  x,y,z=row['subject'],row['middle'],row['answer'];r1,r2=row['relations'];source=row['source_url'];s=Path(row['snapshot_path']);raw=s.read_bytes(); h=hashlib.sha256(raw).hexdigest()
  assert row['excerpt1'] in raw.decode('utf8') and row['excerpt2'] in raw.decode('utf8')
  fids=[uid('fact',x+'|'+r1+'|'+y),uid('fact',y+'|'+r2+'|'+z)];nodes=[uid('entity',x),uid('entity',y),z];cid=uid('chain','|'.join(fids));q=row['question']
  if q.casefold() in seen or q.casefold() in old:
   reject.append({'question':q,'reason':'DUPLICATE_QUESTION','batch':row['batch']});continue
  seen.add(q.casefold()); evidence=[]
  for i,(sub,obj,rel,ex) in enumerate([(x,y,r1,row['excerpt1']),(y,z,r2,row['excerpt2'])]):
   ev={'evidence_id':uid('evidence',fids[i]+'|'+source),'fact_id':fids[i],'subject_vi':sub,'relation_id':rel,'object_vi':obj,'evidence_passage':ex,'evidence_location':row['locations'][i],'source_url':source,'source_language':'vi','source_hash':h,'hash_scope':'saved_excerpt_text_not_html','saved_path':s.as_posix(),'verification_status':'CANDIDATE_UNVERIFIED','human_verified':False}
   evidence.append(ev)
   fact={'fact_id':fids[i],'subject_id':nodes[i],'subject_vi':sub,'relation_id':rel,'object_id':nodes[i+1] if i==0 else '', 'object_vi':obj,'source_url':source,'evidence_id':ev['evidence_id'],'evidence_passage':ex,'evidence_location':ev['evidence_location'],'source_hash':h,'hash_scope':ev['hash_scope'],'saved_path':s.as_posix(),'verification_status':'CANDIDATE_UNVERIFIED'}
   if fact['fact_id'] in facts:assert facts[fact['fact_id']]==fact
   facts[fact['fact_id']]=fact
  d=QADraft(sample_id=uid('qa',cid),question=q,answer=z,hop_count=2,chain_id=cid,ordered_fact_ids=fids,subquestions=row['subquestions'],intermediate_answers=[y,z],final_answer_id_or_literal={'kind':'literal','value':z},evidence_references=evidence,evidence_status=['SOURCE_PASSAGE_CANDIDATE']*2,fact_validation_status='UNVERIFIED',semantic_validation_status='NEEDS_HUMAN_REVIEW',temporal_status=row['temporal_status'],answer_ambiguity_status='UNKNOWN_NEEDS_REVIEW',warning_reasons=['SINGLE_DOCUMENT_SHORTCUT','SOURCE_NOT_HUMAN_VERIFIED']+row['warnings'],relation_path=[r1,r2],entity_path=nodes,source_lineage={'source_url':source,'snapshot_path':s.as_posix(),'source_hash':h,'hash_scope':'excerpt_snapshot','internal_batch':row['batch']})
  if row['quality_status']=='REJECT':reject.append({'question':q,'reason':row['reason'],'batch':row['batch']});continue
  chains.append({'chain_id':cid,'fact_ids':fids,'entity_path':nodes,'relation_path':[r1,r2],'hop_count':2,'verification_status':'DRAFT_UNVERIFIED','source_url':source})
  samples.append({'draft':d.model_dump(mode='json'),'quality_status':row['quality_status'],'quality_reason':row['reason'],'structural_multihop':'STRUCTURAL_MULTI_HOP','retrieval_classification':'SINGLE_DOCUMENT_SUFFICIENT','shortcut_analysis':'Hai fact nằm trong cùng trang; không yêu cầu nhiều tài liệu.','domain':row['domain'],'batch':row['batch'],'review_status':'DRAFT_UNVERIFIED','gold_eligible':False,'released':False})
 used={fid for c in chains for fid in c['fact_ids']};facts={k:v for k,v in facts.items() if k in used}
 assert len({c['chain_id'] for c in chains})==len(chains)
 for q in samples:
  d=QADraft.model_validate(q['draft']);c=next(c for c in chains if c['chain_id']==d.chain_id)
  assert c['fact_ids']==d.ordered_fact_ids and all(f in facts for f in d.ordered_fact_ids) and d.intermediate_answers[-1]==d.answer
 return sorted(facts.values(),key=lambda f:f['fact_id']),chains,samples,reject

def contents(rows,pytest_result):
 facts,chains,samples,reject=make(rows);buf=io.StringIO(newline='');cols=list(facts[0]);w=csv.DictWriter(buf,fieldnames=cols,lineterminator='\n');w.writeheader();w.writerows(facts)
 stats={'sources_used':len({r['source_url'] for r in rows}),'facts':len(facts),'chains':len(chains),'qa':len(samples),'rejected':len(reject),'quality':dict(Counter(s['quality_status'] for s in samples)),'domains':dict(Counter(s['domain'] for s in samples)),'patterns':dict(Counter(' → '.join(s['draft']['relation_path']) for s in samples)),'retrieval':dict(Counter(s['retrieval_classification'] for s in samples)),'per_batch':{str(i):sum(s['batch']==i for s in samples) for i in range(1,6)}}
 table='\n'.join(f"| {i} | {s['draft']['question']} | {s['draft']['answer']} | {s['quality_status']} | [Nguồn]({s['draft']['evidence_references'][0]['source_url']}) |" for i,s in enumerate(samples,1))
 batch='\n'.join(f"| {i} | {stats['per_batch'][str(i)]} |" for i in range(1,6))
 pat='\n'.join(f'| `{k}` | {v} |' for k,v in stats['patterns'].items())
 report=f'''# Batch 02 — QA candidate tiếng Việt\n\nTạo **{len(samples)} QA mới**, {len(facts)} fact và {len(chains)} chain từ {stats['sources_used']} trang nguồn được dùng, qua 5 lô nội bộ. Đã mở/đọc ít nhất 14 trang có nội dung trong lúc khảo sát; kết quả tìm kiếm không tính là trang đã mở, hai trang báo lỗi 503/cache miss không được tính thành nguồn dữ liệu. Tổng ở dưới mức 150 trang; số trang được dùng không phải số trang toàn Internet.\n\nTất cả 2 hop; 0 3 hop. **{stats['quality'].get('KEEP_DRAFT',0)} KEEP_DRAFT, {stats['quality'].get('REVISE',0)} REVISE**, {len(reject)} REJECT được ghi riêng trong `rejection_stats.json`. Tất cả `DRAFT_UNVERIFIED`, `gold_eligible=false`, `released=false`. Không QA trùng nguyên văn Batch 01; một chain chỉ sinh một QA. Các mẫu REVISE không phải mẫu đạt, và không phải gold.\n\n| Lô nội bộ | QA sau lọc |\n|---|---:|\n{batch}\n\nPhân bố lĩnh vực: `{stats['domains']}`. Phân loại truy xuất: `{stats['retrieval']}`. Mỗi nguồn dùng trong batch chứa đủ hai fact của mẫu tương ứng; các mẫu có shortcut cấp tài liệu, không khẳng định multi-document. Không chứng minh mô hình không thể trả lời trực tiếp, cũng không tự giả định dữ liệu là sai chỉ vì thiếu review.\n\n| Quan hệ | Số mẫu |\n|---|---:|\n{pat}\n\n## Ví dụ thực tế\n\n| # | Câu hỏi | Đáp án ứng viên | Chất lượng | Nguồn hai hop |\n|---|---|---|---|---|\n{table}\n\nKhông có thêm ví dụ để đủ 15. Mỗi QA JSONL dùng envelope `draft` đúng `QADraft`; bên ngoài giữ chất lượng, lĩnh vực, nhãn retrieval và shortcut. `facts.csv` cho biết fact → URL → đoạn, vị trí và hash; `chains.jsonl` và `mintqa_vi.jsonl` giữ ID và thứ tự. `batch02:` và các nhãn `SOURCE_*` là ID nội bộ, không phải QID/property Wikidata.\n\n## Giới hạn\n\nDữ liệu là trích xuất thủ công có kiểm tra cấu trúc và nguồn, không phải xác minh con người. Mỗi fact có snapshot **đoạn trích**, hash chỉ của bản trích đó, không phải HTML gốc hay toàn trang; từ file lưu chưa thể chứng minh không có thông tin mâu thuẫn hoặc shortcut ngoài đoạn. Nhiều fact cùng một bài, không chứng minh độc lập nguồn; chưa kiểm tra mọi đáp án hợp lệ. Tài liệu và thời điểm địa giới có thể thay đổi. Các câu sự kiện–loài có nguy cơ không xác định duy nhất, tên đồng nhất hoặc niên đại cần đối chiếu nên giữ REVISE.\n\nKhông đạt 100 vì 5 lô có phạm vi biên tập hữu hạn, phần lớn chain hai cạnh trong nguồn hoặc lộ đáp án trong một đoạn, hoặc mơ hồ thực thể/đáp án; không nhân hàng loạt template hay giả dữ liệu để đủ số. Vẫn có nguồn khác có thể khảo sát; chưa kết luận thế giới thiếu nguồn. Muốn mở rộng cần thêm nguồn theo cặp quan hệ đa lĩnh vực, lưu nguyên bản hợp lệ và phân xử ngữ nghĩa trước khi tuyển.\n\n## Kiểm tra\n\n` .\\.venv\\Scripts\\python.exe -m pytest -q `: {pytest_result}. Các bước kiểm tra định dạng, khóa ngoại, hash đoạn, trạng thái, loại trùng và tái lập được chạy ngoại tuyến từ `curated_input.json`.\n'''
 return {'facts.csv':buf.getvalue(),'chains.jsonl':''.join(jd(x)+'\n' for x in chains),'mintqa_vi.jsonl':''.join(jd(x)+'\n' for x in samples),'rejection_stats.json':json.dumps({'count':len(reject),'items':reject,'per_batch':stats['per_batch'],'stats':stats},ensure_ascii=False,indent=2)+'\n','report.md':report}

def main():
 p=argparse.ArgumentParser();p.add_argument('--output-dir',default='data/expanded/batch02');p.add_argument('--pytest-result',required=True);a=p.parse_args()
 rows=json.loads(INPUT.read_text(encoding='utf8'));results=contents(rows,a.pytest_result);out=Path(a.output_dir);out.mkdir(parents=True,exist_ok=True)
 if any((out/n).exists() for n in results):raise FileExistsError('Refusing to overwrite Batch 02 artifacts')
 for name,text in results.items():
  with (out/name).open('x',encoding='utf8',newline='') as f:f.write(text)
 print('facts/chains/QA/rejections/report created:',out)
if __name__=='__main__':main()