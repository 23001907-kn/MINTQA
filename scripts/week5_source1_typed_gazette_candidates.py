"""Conservative typed-list extraction with independent whole-clause reconstruction."""
import pathlib,json,re,collections,hashlib
from scripts.week5_source1_parser_experimental import norm,parse
P=pathlib.Path('data/week5/work/source1_batch_stage_20261213_v2')
def read(p):
 with p.open(encoding='utf8') as f:
  for s in f:
   if s.strip():yield json.loads(s)
flags=list(read(P/'experimental_parser_queue.jsonl')); gaz={(r['resolution'],r['clause']):r for r in read(P/'gazette_clause_comparison_v3.jsonl') if r['status']!='EXTRA_OFFICIAL_CLAUSE'};date=json.loads((P/'gazette_legal_dates.json').read_text(encoding='utf8'))
base=[r for r in read(P/'working_candidate_facts.jsonl') if '-typed-gazette-' not in r['fact_id']];byid={x['fact_id']:x for x in base}
def clean(s):return norm(re.sub(r'\s*\(trước sắp xếp;.*$','',s or '',flags=re.I)).casefold()
existing={(clean(x.get('subject')),clean(x.get('object'))) for x in base if str(x.get('source_id'))=='1' and x.get('relation')=='hình thành từ'}
pat=re.compile(r'^Sắp xếp toàn bộ diện tích tự nhiên, quy mô dân số của (.+?) thành (xã|phường) mới có tên gọi là (xã|phường) (.+?)\.?$',re.I)
urls={'congbao_801_802.pdf':'https://congbaocdn.chinhphu.vn/CongBaoCP/CongBao/2025/6/45107/56815-1-801-802.pdf','congbao_803_804.pdf':'https://congbao.chinhphu.vn/cong-bao/cong-bao-so-803-804-ngay-24-06-2025-45119.htm','congbao_805_806.pdf':'https://congbaocdn.chinhphu.vn/CongBaoCP/CongBao/2025/6/45132/56863-1-805-806.pdf'}
out=[];stats=collections.Counter()
for q in flags:
 if q['status']!='POTENTIAL_MISSING_REVIEW' or q['existing_fact_ids']:continue
 g=gaz[(q['resolution'],q['clause'])];text=norm(g['official_clause_text']);m=pat.fullmatch(text)
 if not m or m[2].casefold()!=m[3].casefold():continue
 body=m[1]
 if any(x in body.casefold() for x in ('một phần','còn lại','sắp xếp','theo quy định','(')):continue
 chunks=re.split(r'\s*,\s*|\s+và\s+',body);units=[];kind=None;failed=False
 for chunk in chunks:
  chunk=re.sub(r'^các\s+','',chunk.strip(),flags=re.I);qtype=re.match(r'^(thị trấn|phường|xã)\s+(.+)$',chunk,re.I)
  if qtype:kind=qtype[1].lower();name=qtype[2].strip()
  else:name=chunk
  if not kind or not name or re.search(r'\b(?:xã|phường|thị trấn|diện tích|dân số|thành|của|các)\b',name,re.I):failed=True;break
  if re.search(r'\d',name) and kind!='phường':failed=True;break
  units.append(kind+' '+name)
 if failed or len(units)<2 or len(set(map(clean,units)))!=len(units):continue
 pred=parse(text)
 if not pred or [clean(x['object']) for x in pred]!=[clean(x) for x in units] or any(x['scope']!='whole' for x in pred):continue
 # The prior extractor already handles homogeneous lists; only process mixed types.
 if len({x.split(' ',1)[0] if not x.startswith('thị trấn ') else 'thị trấn' for x in units})<2:continue
 parentid=f"S1-{q['resolution']}-{q['clause']:03d}-parent";parent=byid.get(parentid)
 if not parent:stats['parent_missing']+=1;continue
 subject=parent['subject'];target=(m[3]+' '+m[4]).strip().rstrip('.')
 if norm(subject.split(' (')[0]).casefold()!=norm(target).casefold():stats['subject_mismatch']+=1;continue
 legal=date[q['resolution']]
 if legal['gazette_sha256']!=g['official_gazette_pdf_sha256'] or not legal['operation_2025_07_01']:raise ValueError('date/provenance mismatch')
 for i,obj in enumerate(units,1):
  fid=f"S1-{q['resolution']}-{q['clause']:03d}-typed-gazette-{i:02d}"
  if (clean(subject),clean(obj)) in existing:stats['name_match_needs_identity']+=1;continue
  r={'fact_id':fid,'source_id':'1','source_ids':['1'],'domain':'hành chính','label':'New','subject':subject,'subject_qid':None,'relation':'hình thành từ','object':obj+' (trước sắp xếp; cần định danh)','object_qid':None,'old_value':None,'intermediate_values':None,'effective_date':'2025-07-01','passed_date':'2025-06-16','doc_url':urls[g['official_gazette_file']],'quote':text,'access_date':'2026-12-13','label_source':'official_doc','in_sample':False,'check_result':'UNVERIFIED','fail_reason':None,'provenance':[{'source':'official_gazette','file':g['official_gazette_file'],'sha256':g['official_gazette_pdf_sha256'],'resolution':q['resolution'],'article':1,'clause':q['clause'],'scope':'toàn bộ diện tích tự nhiên, quy mô dân số','subject_parent_candidate_id':parentid}],'review':{'candidate_status':'PROVISIONAL_NOT_FROZEN','document_effective_date':'2025-06-16','government_operation_start':'2025-07-01','identity':'pending','dedup':'pending cross-source semantic verification','new':'pending Wikidata historical check'}}
  out.append(r);existing.add((clean(subject),clean(obj)))
 stats['clauses']+=1
p=P/'typed_gazette_candidate_stage.jsonl';p.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in out),encoding='utf8')
print(json.dumps({'rows':len(out),'stats':dict(stats),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()},ensure_ascii=False))