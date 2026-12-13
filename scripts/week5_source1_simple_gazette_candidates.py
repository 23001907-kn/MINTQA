"""Extract narrow, complete-list candidate triples from 29 simple Gazette clauses.
This dataset is provisional and is NOT a frozen or verified benchmark universe.
"""
import pathlib,json,re,collections,hashlib
from scripts.week5_source1_parser_experimental import norm,parse
P=pathlib.Path('data/week5/work/source1_batch_stage_20261213_v2');B=pathlib.Path('data/week5/runs/week5_completion_20261213/candidate_facts.jsonl')
def read(p):
 with p.open(encoding='utf8') as f:
  for s in f:
   if s.strip():yield json.loads(s)
qs=list(read(P/'experimental_parser_queue.jsonl'));gs={(r['resolution'],r['clause']):r for r in read(P/'gazette_clause_comparison_v3.jsonl') if r['status']!='EXTRA_OFFICIAL_CLAUSE'};byid={x['fact_id']:x for x in read(B)}
for name in ('source1_corrected_candidates_overlay.jsonl','source1_1687_059_correction_overlay.jsonl','source1_type_correction_overlay.jsonl','source1_joined_object_correction_overlay.jsonl','1674_102_candidate_correction_stage.jsonl','source4_minister_candidates_stage.jsonl'):
 for row in read(P/name):byid[row['fact_id']]=row
base=list(byid.values());ids=set(byid)
dates=json.loads((P/'gazette_legal_dates.json').read_text(encoding='utf8'))
def canon(s):return norm(re.sub(r'\s*\(trước sắp xếp;.*$','',s or '',flags=re.I)).casefold()
existing={(canon(x.get('subject')),canon(x.get('object'))) for x in base if str(x.get('source_id'))=='1' and x.get('relation')=='hình thành từ'}
pat=re.compile(r'^Sắp xếp toàn bộ diện tích tự nhiên, quy mô dân số của các (xã|phường) (.+?) thành (xã|phường) mới có tên gọi là (xã|phường) (.+?)\.?$',re.I)
urls={'congbao_801_802.pdf':'https://congbaocdn.chinhphu.vn/CongBaoCP/CongBao/2025/6/45107/56815-1-801-802.pdf','congbao_803_804.pdf':'https://congbao.chinhphu.vn/cong-bao/cong-bao-so-803-804-ngay-24-06-2025-45119.htm','congbao_805_806.pdf':'https://congbaocdn.chinhphu.vn/CongBaoCP/CongBao/2025/6/45132/56863-1-805-806.pdf'}
out=[];review=[]
for q in qs:
 if q['status']!='POTENTIAL_MISSING_REVIEW' or q['existing_fact_ids']:continue
 g=gs[(q['resolution'],q['clause'])];d=dates[q['resolution']];assert d['gazette_sha256']==g['official_gazette_pdf_sha256'] and d['effective_from_passed'] and d['operation_2025_07_01'] and d['passed_matches']==[['16','6','2025']];text=norm(g['official_clause_text']);m=pat.fullmatch(text)
 if not m or any(w in m[2].casefold() for w in ('một phần','còn lại','theo quy định','(')):continue
 if m[3].casefold()!=m[4].casefold():continue
 raw_names=re.split(r'\s*,\s*|\s+và\s+',m[2]);
 if not all(raw_names) or any(re.search(r'\b(?:xã|phường|thị trấn|diện tích|dân số|thành|của)\b',z,re.I) for z in raw_names):continue
 independent=[m[1].lower()+' '+z for z in raw_names];parsed=parse(text)
 if not parsed or [canon(z['object']) for z in parsed]!=[canon(z) for z in independent] or any(z['scope']!='whole' for z in parsed):continue
 parentid=f"S1-{q['resolution']}-{q['clause']:03d}-parent";parent=byid.get(parentid)
 if not parent:review.append((parentid,'missing_parent'));continue
 # The legal object is checked against the typed name in the existing parent candidate.
 target=(m[4]+' '+m[5]).strip().rstrip('.');subject=parent.get('subject','')
 if norm(subject.split(' (')[0]).casefold()!=norm(target).casefold():review.append((parentid,'subject_mismatch'));continue
 for i,obj in enumerate(independent,1):
  fid=f"S1-{q['resolution']}-{q['clause']:03d}-simple-gazette-{i:02d}"
  if fid in ids or (canon(subject),canon(obj)) in existing:review.append((fid,'existing_possible'));continue
  row={'fact_id':fid,'source_id':'1','domain':'hành chính','label':'New','subject':subject,'subject_qid':None,'relation':'hình thành từ','object':obj+' (trước sắp xếp; cần định danh)','object_qid':None,'old_value':None,'intermediate_values':None,'effective_date':'2025-06-16','passed_date':'2025-06-16','doc_url':urls[g['official_gazette_file']],'quote':text,'access_date':'2026-12-13','label_source':'official_doc','in_sample':False,'check_result':'UNVERIFIED','fail_reason':None,'provenance':[{'source':'official_gazette','file':g['official_gazette_file'],'sha256':g['official_gazette_pdf_sha256'],'resolution':q['resolution'],'article':1,'clause':q['clause'],'scope':'toàn bộ diện tích tự nhiên, quy mô dân số','subject_parent_candidate_id':parentid}],'review':{'candidate_status':'PROVISIONAL_NOT_FROZEN','document_effective_date':'2025-06-16','government_operation_start':'2025-07-01','date_caveat':'Legal resolution effective date differs from government operation start.','identity':'pending legal identity and QID','dedup':'pending cross-source semantic reconciliation','new':'pending Wikidata historical check'}}
  out.append(row);ids.add(fid);existing.add((canon(subject),canon(obj)))
outpath=P/'simple_gazette_candidate_stage.jsonl';outpath.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in out),encoding='utf8')
print(json.dumps({'rows':len(out),'clauses':len({(x['provenance'][0]['resolution'],x['provenance'][0]['clause']) for x in out}),'skipped':review,'sha256':hashlib.sha256(outpath.read_bytes()).hexdigest()},ensure_ascii=False))