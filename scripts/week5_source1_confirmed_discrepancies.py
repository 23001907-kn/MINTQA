"""Record visual PDF/Gazette comparisons as a reversible review overlay."""
import json,pathlib
P=pathlib.Path('data/week5/work/source1_batch_stage_20261213_v2')
rows=[json.loads(s) for s in (P/'gazette_clause_comparison_v3.jsonl').read_text(encoding='utf8').splitlines()]; ix={(x['resolution'],x['clause']):x for x in rows}
res=[]
for n,k,pages,ids in [('1674',102,[7],['S1-1674-102-parent']),('1679',3,[1],['S1-1679-003-parent']),('1679',7,[2],['S1-1679-007-parent'])]:
 x=ix[(n,k)];res.append({'resolution':n,'article':1,'clause':k,'signed_pdf':f'data/week5/runs/prompt02a_20261208/signed_resolutions/{n}.pdf','signed_pdf_pages':pages,'gazette_pdf':x['official_gazette_file'],'gazette_pdf_page':77 if n=='1674' else 20 if k==3 else 21,'official_gazette_pdf_sha256':x['official_gazette_pdf_sha256'],'official_clause_text':x['official_clause_text'],'stored_clause_text':x['stored_clause_text'],'linked_candidate_ids':ids,'review_status':'SOURCE_TEXT_DIFFERENCE_CONFIRMED','candidate_action':'QUARANTINE_PARENT_SUBJECT_REQUIRES_REVIEW' if n=='1679' and k==3 else 'REVIEW_QUOTE_AND_RELATED_FACTS','caveat':'Official signed PDF and Gazette match for the clause. A difference in transcript alone does not establish Wikidata or all conditions for a candidate verdict.'})
(P/'confirmed_source_discrepancies.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in res),encoding='utf8')
print('confirmed',len(res))