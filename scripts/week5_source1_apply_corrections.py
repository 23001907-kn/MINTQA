"""Stage three reversible source corrections; old facts stay untouched."""
import json,pathlib,copy,hashlib
P=pathlib.Path('data/week5/work/source1_batch_stage_20261213_v2');base=pathlib.Path('data/week5/runs/week5_completion_20261213/candidate_facts.jsonl')
facts={x['fact_id']:x for x in (json.loads(s) for s in base.read_text(encoding='utf8').splitlines()) if x['fact_id'] in {'S1-1679-003-parent','S1-1679-007-parent','S1-1674-102-parent'}}
assert len(facts)==3
gaz={(x['resolution'],x['clause']):x for x in (json.loads(s) for s in (P/'gazette_clause_comparison_v3.jsonl').read_text(encoding='utf8').splitlines()) if (x['resolution'],x['clause']) in {('1679',3),('1679',7),('1674',102)}}
out=[]
for fid,key,page,issue in [('S1-1679-003-parent',('1679',3),1,'QUARANTINED_NEW_SUBJECT_NOT_ESTABLISHED_BY_OFFICIAL_CLAUSE'),('S1-1679-007-parent',('1679',7),2,'QUOTE_CORRECTED_PRESERVE_SUBJECT_AND_UNVERIFIED_VERDICT'),('S1-1674-102-parent',('1674',102),7,'QUOTE_CORRECTED_OLD_COMMUNE_TYPE')]:
 old=facts[fid];new=copy.deepcopy(old);g=gaz[key];new['quote']=' '.join(g['official_clause_text'].split());new['check_result']='UNVERIFIED';new['fail_reason']=None
 new['source_correction']={'status':issue,'signed_pdf':f'data/week5/runs/prompt02a_20261208/signed_resolutions/{key[0]}.pdf','signed_pdf_page':page,'official_gazette_file':g['official_gazette_file'],'official_gazette_pdf_sha256':g['official_gazette_pdf_sha256'],'prior_quote':old['quote'],'original_fact_id':fid,'candidate_inclusion':'EXCLUDE_PENDING_REVIEW' if key==('1679',3) else 'REVIEW','reason':'Original legal text confirms clause 3 is adjustment, not creation of a new commune.' if key==('1679',3) else 'Preserve original verdict and review additional conditions and semantic dedup.'}
 out.append(new)
(P/'source1_corrected_candidates_overlay.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in out),encoding='utf8');print('corrected copies',len(out),'quarantined',1)