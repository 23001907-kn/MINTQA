"""Stage narrow corrections from Gazette-linked type disagreement; keep all verdicts unverified."""
import pathlib,json,copy,re
P=pathlib.Path('data/week5/work/source1_batch_stage_20261213_v2');B=pathlib.Path('data/week5/runs/week5_completion_20261213/candidate_facts.jsonl')
issues=[json.loads(s) for s in (P/'source1_type_disagreements_review.jsonl').read_text(encoding='utf8').splitlines()]
ids={x['fact_id'] for x in issues if (x['resolution'],x['clause'])!=('1687',59)}
base={x['fact_id']:x for x in (json.loads(s) for s in B.read_text(encoding='utf8').splitlines()) if x['fact_id'] in ids}
assert len(ids)==25 and len(base)==25
out=[]
for x in issues:
 fid=x['fact_id']
 if fid not in ids:continue
 row=copy.deepcopy(base[fid]);old=row['object'];row['object']=x['official_parser_object']+' (trước sắp xếp; cần định danh)';row['object_qid']=None;row['quote']=' '.join(x['official_clause_text'].split());row['check_result']='UNVERIFIED';row['fail_reason']=None
 row['source_correction']={'reason':'Công báo xác định nhóm các xã; loại thị trấn ở candidate cũ không khớp.','prior_object':old,'gazette_pdf':x['gazette_pdf'],'article':1,'clause':x['clause'],'identity_and_wikidata_status':'UNVERIFIED','dedup_status':'PENDING'};out.append(row)
(P/'source1_type_correction_overlay.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in out),encoding='utf8');print('corrected copies',len(out),'other 2 included in 1687 overlay')