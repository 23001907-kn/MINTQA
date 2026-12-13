import json, hashlib
from pathlib import Path
from collections import Counter
R=Path(__file__).resolve().parents[1]
S=R/'data/week5/runs/prompt05a_20261209'
D=R/'data/week5/runs/prompt05b_20261209'
P=json.loads(r'''{"note":"C\u1ea7n \u0111\u1ecdc quy\u1ebft \u0111\u1ecbnh Ch\u1ee7 t\u1ecbch n\u01b0\u1edbc, x\u00e1c minh ng\u00e0y hi\u1ec7u l\u1ef1c v\u00e0 ki\u1ec3m tra li\u00ean t\u1ee5c t\u1edbi m\u1ed1c.","facts":[{"fact_id":"s4-05b-foreign-001","source_id":"4","domain":"nh\u00e2n s\u1ef1","relation":"b\u1ed9 tr\u01b0\u1edfng ch\u00ednh th\u1ee9c","label":"Updated","subject":"B\u1ed9 Ngo\u1ea1i giao","subject_qid":null,"object":"L\u00ea Ho\u00e0i Trung","object_qid":null,"old_value":"B\u00f9i Thanh S\u01a1n","effective_date":null,"passed_date":"2025-10-25","doc_url":"https://xaydungchinhsach.chinhphu.vn/quoc-hoi-phe-chuan-bo-nhiem-3-bo-truong-119251025120404935.htm","intermediate_values":[],"quote":null,"access_date":"2026-12-09","label_source":"news","in_sample":false,"check_result":"not_checked","fail_reason":"Ch\u01b0a \u0111\u1ed1i chi\u1ebfu quy\u1ebft \u0111\u1ecbnh b\u1ed5 nhi\u1ec7m g\u1ed1c v\u00e0 ng\u00e0y hi\u1ec7u l\u1ef1c, ch\u01b0a x\u00e1c minh \u0111\u1ecbnh danh hai m\u1ed1c, QID v\u00e0 Wikidata l\u1ecbch s\u1eed.","source_verified":false,"temporal_verified":false,"identity_verified":false,"wikidata_verified":false,"benchmark_verified":false,"label_status":"provisional","qid_candidates":{"subject":"Q6867039","old_value":"Q30921853","object":"Q10787630"},"t1_evidence":"https://quochoi.vn/vanphongquochoi/tochucdangtoanthe/Pages/trang-chu.aspx?ItemID=57649","t2_evidence":"https://xaydungchinhsach.chinhphu.vn/quoc-hoi-phe-chuan-bo-nhiem-3-bo-truong-119251025120404935.htm"}],"event":{"ministry":"B\u1ed9 N\u00f4ng nghi\u1ec7p v\u00e0 M\u00f4i tr\u01b0\u1eddng","person":"\u0110\u1ed7 \u0110\u1ee9c Duy","role":"suspended","observed_date":"2025-07-17","effective_date":null,"source_url":"https://chinhphu.vn/?docid=214649&pageid=27160","note":"T\u1ea1m \u0111\u00ecnh ch\u1ec9 kh\u00f4ng \u0111\u1ed3ng ngh\u0129a mi\u1ec5n nhi\u1ec7m ho\u1eb7c khuy\u1ebft ch\u1ee9c."},"note2021":"Ngh\u1ecb quy\u1ebft 27/2021/QH15 ph\u00ea chu\u1ea9n; c\u1ea7n quy\u1ebft \u0111\u1ecbnh b\u1ed5 nhi\u1ec7m v\u00e0 ki\u1ec3m tra li\u00ean t\u1ee5c.","note154":"Ngh\u1ecb quy\u1ebft 154/2024/QH15 ph\u00ea chu\u1ea9n; c\u1ea7n quy\u1ebft \u0111\u1ecbnh b\u1ed5 nhi\u1ec7m v\u00e0 hi\u1ec7u l\u1ef1c ri\u00eang.","note166":"Ngh\u1ecb quy\u1ebft 166/2024/QH15 ph\u00ea chu\u1ea9n; c\u1ea7n \u0111\u1ed1i chi\u1ebfu quy\u1ebft \u0111\u1ecbnh Ch\u1ee7 t\u1ecbch n\u01b0\u1edbc v\u00e0 hi\u1ec7u l\u1ef1c ri\u00eang.","note184":"Ngh\u1ecb quy\u1ebft 184/2025/QH15 ph\u00ea chu\u1ea9n b\u1ed5 nhi\u1ec7m; c\u1ea7n quy\u1ebft \u0111\u1ecbnh Ch\u1ee7 t\u1ecbch n\u01b0\u1edbc v\u00e0 ki\u1ec3m tra li\u00ean t\u1ee5c \u0111\u1ebfn T2.","acting":"Ch\u1ec9 c\u00f3 c\u0103n c\u1ee9 giao quy\u1ec1n, ch\u01b0a x\u00e1c minh t\u00ecnh tr\u1ea1ng ch\u1ee9c v\u1ee5 ch\u00ednh th\u1ee9c; kh\u00f4ng t\u1ef1 k\u1ebft lu\u1eadn khuy\u1ebft."}''')
D.mkdir(exist_ok=False)
read=lambda p:[json.loads(x) for x in p.read_text(encoding='utf-8').splitlines() if x.strip()]
write=lambda p,rows:p.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows),encoding='utf-8')
rows=read(S/'minister_inventory.jsonl')
assert len(rows)==32 and len({r['slot_id'] for r in rows})==32
u21='https://quochoi.vn/vanphongquochoi/tochucdangtoanthe/Pages/trang-chu.aspx?ItemID=57649'
u154='https://quochoi.vn/tintuc/Pages/tin-hoat-dong-cua-quoc-hoi.aspx?ItemID=88862'
u166='https://quochoi.vn/tintuc/Pages/tin-hoat-dong-cua-quoc-hoi.aspx?ItemID=91550'
u184='https://quochoi.vn/tintuc/Pages/tin-hoat-dong-cua-quoc-hoi.aspx?ItemID=92747'
u67='https://quochoi.vn/pages/tim-kiem.aspx?ItemID=69723'
for r in rows:
 i=int(r['slot_id'][-2:]); t=r['moment']; r['legal_approval_url']=None; r['legal_approval_id']=None; r['approval_effective_date']=None
 if t=='T1':
  if i in [1,3,4,7,8,9,11,12,13,14,16,17]: r.update(legal_approval_url=u21,legal_approval_id='27/2021/QH15',approval_effective_date='2021-07-28',review=P['note2021'])
  if i in [5,15]: r.update(legal_approval_url=u154,legal_approval_id='154/2024/QH15',review=P['note154'])
  if i in [6,10]: r.update(legal_approval_url=u166,legal_approval_id='166/2024/QH15',approval_effective_date='2024-11-28',review=P['note166'])
  if i==18:r.update(legal_approval_url=u67,legal_approval_id='67/2022/QH15',review=P['note'])
  if i==2:r.update(review=P['note'])
 else:
  if i in [9,11,14]: r.update(legal_approval_url=u184,legal_approval_id='184/2025/QH15',approval_effective_date='2025-02-18',review=P['note184'])
  if i==7:r.update(review=P['acting'])
 r['original_appointment_decision_verified']=False; r['snapshot_verified']=False
write(D/'inventory.jsonl',rows)
events=read(S/'timeline.jsonl')+[P['event']]
write(D/'timeline.jsonl',events)
write(D/'facts.jsonl',P['facts'])
stats={'t1_slots':sum(x['moment']=='T1' for x in rows),'t2_slots':sum(x['moment']=='T2' for x in rows),'t1_snapshot_verified':sum(x['moment']=='T1' and x['snapshot_verified'] for x in rows),'t2_snapshot_verified':sum(x['moment']=='T2' and x['snapshot_verified'] for x in rows),'missing_original_appointment_decision':sum(not x['original_appointment_decision_verified'] for x in rows),'approval_document_found':sum(bool(x['legal_approval_id']) for x in rows),'approval_document_effective_date_known':sum(bool(x['approval_effective_date']) for x in rows),'observed_acting_events':sum(x['role']=='acting' for x in events),'observed_suspension_events':sum(x['role']=='suspended' for x in events),'updated_candidates':len(P['facts']),'benchmark_verified':sum(x['benchmark_verified'] for x in P['facts'])}
(D/'statistics.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
files=[S/'minister_inventory.jsonl',S/'timeline.jsonl',S/'manifest.json',R/'data/week5/runs/prompt04d_20261209/facts_corrected.jsonl']
(D/'manifest.json').write_text(json.dumps({'inputs_sha256':{str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},'status':'PARTIAL'},indent=2)+'\n',encoding='utf-8')
print(json.dumps(stats))

