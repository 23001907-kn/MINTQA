import json,hashlib,pathlib,collections
p=pathlib.Path('data/week5/runs/prompt07f_20261209'); source=pathlib.Path('data/week5/runs/prompt07b_20261209/sample_1_v2.jsonl')
a=[json.loads(x) for x in source.read_text(encoding='utf-8').splitlines() if x.strip()]
out=[]
for i,x in enumerate(a):
 f=x['fact']
 if i<2:
  c={'C1':'PASS','C2':'UNVERIFIED','C3':'N/A','C4':'UNVERIFIED','C5':'UNVERIFIED'}
  evidence={'C1':{'source_url':f['doc_url'],'pdf':'data/week5/runs/prompt02a_20261208/signed_resolutions/'+('1668' if i==0 else '1669')+'.pdf','page':2,'article':1,'clause':7,'quote':f['quote'],'note':'\u0110\u1ed1i chi\u1ebfu \u1ea3nh PDF kho\u1ea3n 7; quan h\u1ec7 ch\u1ec9 bao g\u1ed3m ph\u1ea7n c\u00f2n l\u1ea1i c\u1ee7a \u0111\u01a1n v\u1ecb c\u0169.'},'C2':{'reason':'Ch\u01b0a c\u00f3 revision Wikidata T1 v\u00e0 \u00e1nh x\u1ea1 quan h\u1ec7.'},'C3':{'reason':'New'},'C4':{'reason':'Ch\u01b0a x\u00e1c minh QID v\u00e0 \u0111\u1ecbnh danh c\u0169/m\u1edbi.'},'C5':{'reason':'Quan h\u1ec7 nhi\u1ec1u ti\u1ec1n nhi\u1ec7m; ch\u01b0a c\u00f3 c\u00e2u h\u1ecfi t\u1ef1 nhi\u00ean m\u1ed9t \u0111\u00e1p \u00e1n kh\u00f4ng l\u1ed9 \u0111\u00e1p \u00e1n.','question':'\u0110\u01a1n v\u1ecb c\u1ea5p x\u00e3 c\u0169 n\u00e0o g\u00f3p ph\u1ea7n h\u00ecnh th\u00e0nh '+f['subject']+'?'}}
  out.append({'fact_id':f['fact_id'],'subject':f['subject'],'relation':f['relation'],'object':f['object'],'label':f['label'],'conditions':c,'condition_evidence':evidence,'verdict':'UNVERIFIED','work_status':'checked'})
 else:
  out.append({'fact_id':f['fact_id'],'subject':f['subject'],'relation':f['relation'],'object':f['object'],'label':f['label'],'conditions':None,'condition_evidence':{},'verdict':None,'work_status':'not_started'})
with (p/'source1_verdicts.jsonl').open('x',encoding='utf-8') as o:
 for x in out:o.write(json.dumps(x,ensure_ascii=False)+'\n')
stats={'sample':len(out),'checked':2,'not_started':28,'in_progress':0,'pass':0,'fail':0,'unverified':2,'not_yet_assessed':28,'n_decided_checked':0,'wilson':None,'projected_yield':None,'condition_counts_checked':{k:dict(collections.Counter(x['conditions'][k] for x in out if x['conditions'])) for k in ['C1','C2','C3','C4','C5']},'status':'PARTIAL'}
(p/'source1_statistics.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf-8')
(p/'sample1_hash.txt').write_text(hashlib.sha256(source.read_bytes()).hexdigest()+'\n',encoding='ascii')
assert len(a)==30 and [x['fact_id'] for x in a]==[x['fact_id'] for x in out]
print(json.dumps(stats,ensure_ascii=False))

