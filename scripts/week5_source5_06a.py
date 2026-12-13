import json, hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1]
P=json.loads(r'''{"qn":"t\u1ec9nh Qu\u1ea3ng Ninh","cb":"t\u1ec9nh Cao B\u1eb1ng","secretary":"b\u00ed th\u01b0 t\u1ec9nh/th\u00e0nh \u1ee7y","chair":"ch\u1ee7 t\u1ecbch UBND","vu":"V\u0169 \u0110\u1ea1i Th\u1eafng","quan":"Qu\u1ea3n Minh C\u01b0\u1eddng","phan":"Phan Th\u0103ng An","note":"Ngu\u1ed3n 03C.2 l\u00e0 quan s\u00e1t gi\u1eefa n\u0103m ho\u1eb7c th\u00e1ng 10, kh\u00f4ng ch\u1ee9ng minh gi\u00e1 tr\u1ecb t\u1ea1i T2; ch\u01b0a ki\u1ec3m tra quy\u1ebft \u0111\u1ecbnh v\u00e0 t\u00ednh li\u00ean t\u1ee5c t\u1ea1i hai m\u1ed1c.","missing":"C\u1ea7n ki\u1ec3m tra th\u1eddi \u0111i\u1ec3m \u00f4ng Tr\u1ea7n H\u1ed3ng Minh chuy\u1ec3n c\u00f4ng t\u00e1c cu\u1ed1i 2024; ch\u01b0a x\u00e1c minh ng\u01b0\u1eddi gi\u1eef ch\u1ee9c ch\u00ednh th\u1ee9c t\u1ea1i T1.","quote":"Quy\u1ebft \u0111\u1ecbnh s\u1ed1 2568-Q\u0110NS/TW","t1url":"https://media.baoquangninh.vn/upload/epaper/pages/38406/file/ngay_31_20503730122024.pdf","t2url":"https://xaydungchinhsach.chinhphu.vn/dong-chi-quan-minh-cuong-giu-chuc-vu-bi-thu-tinh-uy-quang-ninh-11925120310041018.htm","cburl":"https://xaydungchinhsach.chinhphu.vn/dong-chi-phan-thang-an-giu-chuc-vu-bi-thu-tinh-uy-cao-bang-119251203163400215.htm","reason":"Ch\u01b0a \u0111\u1ecdc quy\u1ebft \u0111\u1ecbnh g\u1ed1c, hi\u1ec7u l\u1ef1c ch\u1ee9c v\u1ee5, li\u00ean t\u1ee5c t\u1edbi T2; QID v\u00e0 Wikidata l\u1ecbch s\u1eed ch\u01b0a ki\u1ec3m.","qnt1":"https://datafiles.chinhphu.vn/cpp/files/vbpq/2024/12/1608-ttg.signed.pdf","qnt2":"https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/9/2129-ttg.signed.pdf","cbsrc":"https://xaydungchinhsach.chinhphu.vn/danh-sach-chu-tich-pho-chu-tich-ubnd-cac-tinh-thanh-pho-moi-sau-sap-xep-sap-nhap-11925062507103735.htm"}''')
OLD=R/'data/week5/runs/prompt03c2_20261208'
D=R/'data/week5/runs/prompt06a_20261209'
D.mkdir(exist_ok=False)
def read(p):return [json.loads(x) for x in p.read_text(encoding='utf-8').splitlines() if x.strip()]
def write(p,rs):p.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rs),encoding='utf-8')
rows=[r for r in read(OLD/'leadership_review.jsonl') if r['group']!='merged_new']
assert len(rows)==22 and len(set(x['province'] for x in rows))==11
for r in rows:
 r['legacy_key']=[r['province'],r['office']]; r['review_06a']=P['note']; r['t1_06a']=None; r['t2_06a']=None; r['evidence_06a']=[]
 if r['province']==P['qn'] and r['office']==P['secretary']:
  r['t1_06a']=P['vu'];r['t2_06a']=P['quan'];r['evidence_06a']=[P['t1url'],P['t2url']];r['review_06a']=P['reason']
 if r['province']==P['cb'] and r['office']==P['secretary']:
  r['t2_06a']=P['phan'];r['evidence_06a']=[P['cburl']];r['review_06a']=P['missing']
 if r['office']==P['chair'] and r['province'] in [P['qn'],P['cb']]:
  prev=next(f for f in read(OLD/'updated_candidate_review.jsonl') if f['subject']==r['province']);r['t1_06a']=prev['old_value'];r['t2_06a']=prev['object'];r['evidence_06a']=[prev['t1_evidence'],prev['t2_evidence'],P['qnt1'] if r['province']==P['qn'] else P['cbsrc'],P['qnt2'] if r['province']==P['qn'] else P['cbsrc']];r['review_06a']=P['reason']
write(D/'inventory.jsonl',rows)
facts=read(OLD/'updated_candidate_review.jsonl')
for f in facts:
 f['source_id']='5';f['review_reasons'].append('source_5_source_2_same_fact_retain_original_id');f['benchmark_verified']=False
f=dict(facts[0]);f.update(fact_id='S5-06A-UPD-QUANGNINH-BITHU',subject=P['qn'],relation=P['secretary'],old_value=P['vu'],object=P['quan'],effective_date=None,passed_date='2025-11-28',doc_url=P['t2url'],quote=None,label_source='news',intermediate_values=[],t1_evidence=P['t1url'],t2_evidence=P['t2url'],event_evidence=P['t2url'],original_row_id='S5-06A-UPD-QUANGNINH-BITHU',provenance=[{'source_id':'5','doc_url':P['t1url']},{'source_id':'5','doc_url':P['t2url']}],review_reasons=['effective_date_unverified','qid_unverified','history_incomplete','wikidata_unverified'],review_checks={'t1_endpoint_verified':False,'t2_endpoint_verified':False,'intermediate_history_complete':False})
facts.append(f)
write(D/'fact_review.jsonl',facts)
events=[{'province':P['qn'],'office':P['secretary'],'person':P['quan'],'decision':'2568-QD/TW','passed_date':'2025-11-28','effective_date':None,'url':P['t2url'],'status':'decision_reported'}, {'province':P['cb'],'office':P['secretary'],'person':P['phan'],'decision':'2569-QD/TW','passed_date':'2025-11-28','effective_date':None,'url':P['cburl'],'status':'decision_reported'}]
write(D/'timeline_events.jsonl',events)
stats={'positions':len(rows),'provinces':len(set(x['province'] for x in rows)),'t1_verified':0,'t2_verified':0,'both_verified':0,'confirmed_changes':0,'unchanged_verified':0,'positions_pending':len(rows),'post_october_observed_changes':len(events),'acting_or_in_charge_observed':0,'exact_effective_dates_candidates':sum(bool(f['effective_date']) for f in facts),'updated_candidates':len(facts),'source_verified_facts':0,'benchmark_verified':0,'facts_missing_qid':sum(not f['subject_qid'] or not f['object_qid'] for f in facts),'wikidata_unverified':len(facts),'source2_duplicates':sum(f['fact_id'].startswith('S2-') for f in facts),'unique_after_dedup_with_prior':len(facts),'teacher_decisions':'unknown','warning':'Zero means none verified in this run; timeline, endpoint verification and cross-source checks incomplete.'}
(D/'statistics.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
paths=[OLD/'leadership_review.jsonl',OLD/'updated_candidate_review.jsonl',R/'data/week5/runs/prompt03a_20261208/updated_candidates.jsonl']
(D/'manifest.json').write_text(json.dumps({'inputs_sha256':{str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},'status':'PARTIAL'},indent=2)+'\n',encoding='utf-8')
print(json.dumps(stats,ensure_ascii=False))

