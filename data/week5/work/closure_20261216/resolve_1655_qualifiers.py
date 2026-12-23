import json,pathlib
W=pathlib.Path('data/week5');O=W/'work/closure_20261216';q=O/'nq1655_clause_comparison.jsonl';rows=[json.loads(s) for s in q.read_text(encoding='utf8').splitlines()];legacy=[json.loads(s) for s in (W/'work/source1_batch_stage_20261213_v2/legacy_1622_reconciled_current.jsonl').read_text(encoding='utf8').splitlines()]
for r in rows:
 if r['clause'] not in (62,63):continue
 e=next(x for x in legacy if x['resolution']=='1655' and x['clause']==r['clause'] and x['status']=='LOCALITY_CORROBORATED_OFFICIAL')
 assert r['expected_minus_existing']=={'phường 6':1} and r['existing_minus_expected']=={'phường 6 (thành phố cà mau)':1} and set(e['matching_ids'])<=set(r['candidate_ids'])
 r['status']='TEXT_TRIPLE_MATCH_LOCALITY_CORROBORATED_IDENTITY_UNRESOLVED';r['locality_evidence_urls']=e['identity_evidence_urls'];r['reason']='Địa bàn Phường 6 có nguồn đối chiếu bổ trợ; định danh và trùng xuyên khoản vẫn chưa kết luận.'
q.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows),encoding='utf8');print('61 exact set matches plus 2 locality corroborations; identity remains unresolved')
