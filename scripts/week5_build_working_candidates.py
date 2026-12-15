"""Build mutable working candidate data from immutable run and verified source-text corrections.
This is not a frozen universe or final submission.
"""
import pathlib,json,hashlib,collections,os,re
P=pathlib.Path('data/week5/work/source1_batch_stage_20261213_v2');base=pathlib.Path('data/week5/runs/week5_completion_20261213/candidate_facts.jsonl');out=P/'working_candidate_facts.jsonl'
overlays=['source1_corrected_candidates_overlay.jsonl','source1_1687_059_correction_overlay.jsonl','source1_type_correction_overlay.jsonl','source1_joined_object_correction_overlay.jsonl','1674_102_candidate_correction_stage.jsonl','source4_minister_candidates_stage.jsonl','simple_gazette_candidate_stage.jsonl','source1_sonla_parent_candidates.jsonl','typed_gazette_candidate_stage.jsonl']
def rows(p):
 with p.open(encoding='utf8') as f:
  for line in f:
   if line.strip():yield json.loads(line)
orig={}
for r in rows(base):
 if r['fact_id'] in orig:raise ValueError('duplicate baseline id '+r['fact_id'])
 orig[r['fact_id']]=r
assert len(orig)==11810
replacement=set();additions=set()
for name in overlays:
 for r in rows(P/name):
  k=r['fact_id']
  if k in replacement or k in additions:raise ValueError(('overlay collision',name,k))
  if k in orig:replacement.add(k)
  else:additions.add(k)
  orig[k]=r
assert len(replacement)==45,(len(replacement),sorted(replacement))
# Document commencement and government operation do not by themselves establish every formation relation date.
dates=json.loads((P/'gazette_legal_dates.json').read_text(encoding='utf8'))
clause_keys={(x['resolution'],int(x['clause'])) for x in rows(P/'gazette_clause_comparison_v3.jsonl') if x['status'] not in ('EXTRA_OFFICIAL_CLAUSE','KNOWN_SOURCE_CONFLICT')}
date_corrected=0
for r in orig.values():
 if str(r.get('source_id'))!='1' or r.get('label')!='New' or r.get('relation')!='hình thành từ' or r.get('effective_date') not in ('2025-06-16','2025-07-01'):continue
 m=re.match(r'^(?:S1-)?(16\d\d)-(?:1-)?(\d{3})(?:-|$)',r['fact_id'],re.I)
 if not m or (m[1],int(m[2])) not in clause_keys:continue
 evidence=dates.get(m[1])
 if not evidence or not evidence.get('operation_2025_07_01') or not evidence.get('effective_from_passed') or evidence.get('passed_matches')!=[['16','6','2025']]:continue
 old_date=r['effective_date']
 r['effective_date']=None
 r['fact_date_provenance']={'source':'signed Gazette and week-5 scope','resolution':m[1],'clause':int(m[2]),'previous_provisional_date':old_date,'document_effective_date':'2025-06-16','document_passed_date':'2025-06-16','administrative_operation_date':'2025-07-01','gazette_file':evidence['gazette_file'],'gazette_sha256':evidence['gazette_sha256'],'caveat':'Formation relation date not independently established; instrument date and operation date are distinct.'}
 date_corrected+=1
# Apply traceable spelling corrections only within the exact Gazette resolution and clause.
spelling=[]
for q in rows(P/'parent_34_resolution_reconciliation_20261213_v2.jsonl'):
 if q['status']!='SUBJECT_MISMATCH_REVIEW':continue
 before=q['candidate_triples'][0]['subject'];expected=q['expected_new_unit']
 assert ' (' in before and expected and q['gazette_status']!='KNOWN_SOURCE_CONFLICT'
 after=expected+' ('+before.split(' (',1)[1]
 for r in orig.values():
  m=re.match(r'^(?:S1-)?(16\d\d)-(?:1-)?(\d{3})(?:-|$)',r['fact_id'],re.I)
  if str(r.get('source_id'))!='1' or r.get('subject')!=before or not m or m[1]!=q['resolution'] or int(m[2])!=int(q['clause']):continue
  change={'fact_id':r['fact_id'],'resolution':q['resolution'],'clause':q['clause'],'before':before,'after':after,'official_gazette_file':q['gazette_file'],'official_gazette_sha256':q['gazette_sha256'],'source_text':q['source_text'],'reason':'Remove erroneous spaces within official unit name; no identity, relation or Wikidata conclusion.'}
  change['before_quote']=r.get('quote');change['before_doc_url']=r.get('doc_url')
  urls={'congbao_801_802.pdf':'https://congbaocdn.chinhphu.vn/CongBaoCP/CongBao/2025/6/45107/56815-1-801-802.pdf','congbao_803_804.pdf':'https://congbao.chinhphu.vn/cong-bao/cong-bao-so-803-804-ngay-24-06-2025-45119.htm','congbao_805_806.pdf':'https://congbaocdn.chinhphu.vn/CongBaoCP/CongBao/2025/6/45132/56863-1-805-806.pdf'}
  r['subject']=after;r['quote']=q['source_text'];r['doc_url']=urls[q['gazette_file']];r['subject_spelling_correction']=change
  spelling.append(change)
assert len(spelling)==37 and len({x['fact_id'] for x in spelling})==37
corrections_path=P/'subject_spelling_corrections_20261213.jsonl'
with corrections_path.open('w',encoding='utf8',newline='\n') as f:
 for change in spelling:f.write(json.dumps(change,ensure_ascii=False)+'\n')
tmp=out.with_suffix('.tmp')
with tmp.open('w',encoding='utf8',newline='\n') as f:
 for k in sorted(orig):f.write(json.dumps(orig[k],ensure_ascii=False)+'\n')
 f.flush();os.fsync(f.fileno())
os.replace(tmp,out)
print(json.dumps({'baseline_ids':11810,'replacement_ids':len(replacement),'new_candidate_ids':len(additions),'working_ids':len(orig),'subject_spelling_corrected':len(spelling),'source1_fact_dates_corrected':date_corrected,'quarantined':sum((v.get('source_correction') or {}).get('candidate_inclusion')=='EXCLUDE_PENDING_REVIEW' for v in orig.values()),'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'status':'UNFROZEN_PROVISIONAL'},ensure_ascii=False))