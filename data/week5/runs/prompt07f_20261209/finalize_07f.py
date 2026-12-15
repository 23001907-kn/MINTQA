import json,hashlib,pathlib,collections
R=pathlib.Path('.'); p=R/'data/week5/runs/prompt07f_20261209'
sample=R/'data/week5/runs/prompt07b_20261209/sample_1_v2.jsonl'
rows=[json.loads(s)['fact'] for s in sample.read_text(encoding='utf8').splitlines()]
pages=[2,2,3,2,4,5,4,5,6,5,7,7,3,7,2,2,3,2,10,7,3,3,2,2,4,3,4,4,11,3]
out=[]
for i,f in enumerate(rows):
 bits=f['fact_id'].split('-')
 if i<2: n=bits[0]; clause=int(bits[2])
 else: n=bits[1]; clause=int(bits[2])
 parent=f['relation']=='thu\u1ed9c c\u1ea5p t\u1ec9nh'
 title=f['subject'].split(' (')[0]
 q=('Theo Ngh\u1ecb quy\u1ebft '+n+'/NQ-UBTVQH15, '+title+' \u0111\u01b0\u1ee3c s\u1eafp x\u1ebfp thu\u1ed9c t\u1ec9nh ho\u1eb7c th\u00e0nh ph\u1ed1 n\u00e0o?' if parent else None)
 c={'C1':'PASS','C2':'UNVERIFIED','C3':'N/A','C4':'UNVERIFIED','C5':'PASS' if parent else 'UNVERIFIED'}
 evidence={
 'C1':{'resolution':n+'/NQ-UBTVQH15','article':1,'clause':clause,'page':pages[i],'pdf_path':'data/week5/runs/prompt02a_20261208/signed_resolutions/'+n+'.pdf','url':f['doc_url'],'quote':f['quote'],'method':'\u0110\u1ecdc tr\u1ef1c ti\u1ebfp trang PDF b\u1ea3n k\u00fd s\u1ed1, \u0111\u1ed1i chi\u1ebfu \u0111i\u1ec1u kho\u1ea3n v\u00e0 ph\u1ea1m vi ngh\u1ecb quy\u1ebft.','scope':'ph\u1ea7n c\u00f2n l\u1ea1i' if i in (0,1) else 'theo n\u1ed9i dung kho\u1ea3n'},
 'C2':{'reason':'Ch\u01b0a c\u00f3 d\u1eef li\u1ec7u l\u1ecbch s\u1eed Wikidata t\u1ea1i T1 x\u00e1c nh\u1eadn statement v\u1eafng v\u00e0 \u00e1nh x\u1ea1 property; kh\u00f4ng suy lu\u1eadn v\u1eafng t\u1eeb t\u00ecm ki\u1ebfm.','revision_id':None,'revision_timestamp':None,'document_effective':'2025-06-16','operation_date':'2025-07-01','fact_effective_date':None},
 'C3':{'reason':'Fact mang nh\u00e3n New.'},
 'C4':{'reason':'Ch\u01b0a ki\u1ec3m ch\u1ee9ng QID ch\u1ee7 th\u1ec3 v\u00e0 \u0111\u1ed1i t\u01b0\u1ee3ng; kh\u00f4ng \u0111\u1ed3ng nh\u1ea5t th\u1ef1c th\u1ec3 c\u0169 v\u00e0 m\u1edbi tr\u00f9ng t\u00ean.','subject_temp_id':f.get('subject_temp_id'),'object_temp_id':f.get('object_temp_id')},
 'C5':{'question':q,'reason':'M\u1ed9t c\u1ea5p t\u1ec9nh theo ph\u1ea1m vi ngh\u1ecb quy\u1ebft; c\u00e2u h\u1ecfi kh\u00f4ng n\u00eau t\u00ean \u0111\u1ed1i t\u01b0\u1ee3ng.' if parent else 'Kho\u1ea3n c\u00f3 nhi\u1ec1u \u0111\u01a1n v\u1ecb ti\u1ec1n nhi\u1ec7m; ch\u01b0a t\u00ecm \u0111\u01b0\u1ee3c c\u00e2u h\u1ecfi t\u1ef1 nhi\u00ean, duy nh\u1ea5t, kh\u00f4ng ti\u1ebft l\u1ed9 \u0111\u00e1p \u00e1n; kh\u00f4ng ch\u1ea5p nh\u1eadn c\u00e2u h\u1ecfi \u0111a \u0111\u00e1p \u00e1n.'}}
 out.append({'fact_id':f['fact_id'],'subject':f['subject'],'relation':f['relation'],'object':f['object'],'label':f['label'],'conditions':c,'condition_evidence':evidence,'verdict':'UNVERIFIED','work_status':'checked'})
assert len(out)==30
with (p/'source1_verdicts_final.jsonl').open('x',encoding='utf8',newline='\n') as z:
 for x in out:z.write(json.dumps(x,ensure_ascii=False)+'\n')
count={k:dict(collections.Counter(x['conditions'][k] for x in out)) for k in ['C1','C2','C3','C4','C5']}
stats={'n_sampled':30,'n_checked':30,'n_not_started':0,'n_in_progress':0,'n_pass':0,'n_fail':0,'n_unverified':30,'n_decided':0,'decision_coverage':0.0,'pass_rate_decided':None,'wilson_95':None,'projected_yield':None,'condition_counts':count,'missing_history_t1':30,'missing_verified_identity':30,'parser_errors_proven':0,'parser_error_note':'Kh\u00f4ng th\u1ea5y l\u1ed7i b\u1ed9 ba trong m\u1eabu \u0111\u00e3 \u0111\u1ed1i chi\u1ebfu; kh\u00f4ng suy ra parser \u0111\u00fang to\u00e0n b\u1ed9.'}
(p/'source1_statistics_final.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf8')
combined=[{'source_id':'1',**{k:stats[k] for k in ['n_sampled','n_checked','n_pass','n_fail','n_unverified','n_decided','decision_coverage','pass_rate_decided','wilson_95','projected_yield']}}]
combined.append({'source_id':'2','n_sampled':30,'n_checked':30,'n_pass':0,'n_fail':0,'n_unverified':30,'n_decided':0,'decision_coverage':0.0,'pass_rate_decided':None,'wilson_95':None,'projected_yield':None})
for x in json.loads((R/'data/week5/runs/prompt07c_20261209/statistics.json').read_text(encoding='utf8')):
 combined.append({'source_id':x['source_id'],**{k:x[k] for k in ['n_sampled','n_checked','n_pass','n_fail','n_unverified','n_decided','decision_coverage','pass_rate_decided','projected_yield']},'wilson_95':None})
(p/'combined_statistics.json').write_text(json.dumps(combined,ensure_ascii=False,indent=2),encoding='utf8')
inputs=[sample,R/'data/week5/runs/prompt07b_20261209/manifest.json',R/'data/week5/runs/prompt07e_20261209/verdicts.jsonl',R/'data/week5/runs/prompt07c_20261209/statistics.json']
inputs += sorted(set(R/x['condition_evidence']['C1']['pdf_path'] for x in out))
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
manifest={'sample_sha256':sha(sample),'seed':20261204,'universe_1_v2_sha256':'e616329197c49219ea8432af32c2b956c851ccca50b492fbd3ccd0e9835cf625','input_sha256':{str(x):sha(x) for x in inputs},'sample_ids':[x['fact_id'] for x in out],'limitations':'Ch\u01b0a c\u00f3 c\u00e2u h\u1ecfi C5 \u0111\u1ea1t ti\u00eau ch\u00ed cho 23 fact h\u00ecnh th\u00e0nh t\u1eeb; ch\u01b0a ki\u1ec3m ch\u1ee9ng QID ho\u1eb7c revision T1.'}
(p/'manifest_07f.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(stats,ensure_ascii=False))

