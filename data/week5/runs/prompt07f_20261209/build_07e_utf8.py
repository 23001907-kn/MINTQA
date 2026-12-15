
import json,hashlib,re,collections,pathlib,sys
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
R=pathlib.Path('.')
out=R/'data/week5/runs/prompt07f_20261209/replay_07e'
out.mkdir(exist_ok=False)
def read(p):
 return [json.loads(x) for x in open(p,encoding='utf-8') if x.strip()]
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
sample='data/week5/runs/prompt07b_20261209/sample_2.jsonl'
prev='data/week5/runs/prompt07d_20261209/verdicts.jsonl'
hist='data/week5/runs/prompt03b_20261208/fact_history_final.jsonl'
manifest='data/week5/runs/prompt07b_20261209/manifest.json'
pdf='data/week5/source2/202_2025_QH15.pdf'
s=read(sample); v=read(prev); h={r['fact_id']:r for r in read(hist)}
assert len(s)==30 and len(v)==10 and [x['fact_id'] for x in s[:10]]==[x['fact_id'] for x in v]
url='https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/6/202qh.signed.pdf'
url2='https://portal.vinhlong.gov.vn/portal/wpcds/chuyendoiso/page/xemtin.cpx?item=685b49961a3f9b12b72d69b5'
ca=next(x for x in v if 'CAOBANG' in x['fact_id'])
ca['work_status']='checked'
ca['condition_evidence']['C1']['07e_note']='Th\u00f4ng tin c\u1ee7a C\u1ed5ng Ch\u00ednh ph\u1ee7 \u0111\u01b0\u1ee3c c\u1ed5ng V\u0129nh Long \u0111\u0103ng l\u1ea1i x\u00e1c nh\u1eadn Q\u0110 1257 v\u00e0 1259, nh\u01b0ng hai URL PDF d\u1ef1 \u0111o\u00e1n kh\u00f4ng truy c\u1eadp \u0111\u01b0\u1ee3c; ch\u01b0a \u0111\u1ed1i chi\u1ebfu v\u0103n b\u1ea3n g\u1ed1c.'
ca['condition_evidence']['C1']['alternate_url']=url2
ca['condition_evidence']['C1']['attempted_pdf_urls']=['https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/6/1257-ttg.signed.pdf','https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/6/1259-ttg.signed.pdf']
ca['condition_evidence']['C1']['attempt_result']='web open: Internal Error; c\u00e1c URL ch\u1ec9 l\u00e0 \u0111\u01b0\u1eddng d\u1eabn d\u1ef1 \u0111o\u00e1n, kh\u00f4ng x\u00e1c nh\u1eadn t\u1ed3n t\u1ea1i'
ca['condition_evidence']['C3']['07e_note']='Ngu\u1ed3n thay th\u1ebf n\u00eau c\u1ea3 hai quy\u1ebft \u0111\u1ecbnh c\u00f3 hi\u1ec7u l\u1ef1c 24/06/2025; b\u00e0i b\u00e1o ng\u00e0y 31/12/2025 ghi L\u00ea H\u1ea3i H\u00f2a gi\u1eef ch\u1ee9c l\u00fac 17:11. Ch\u01b0a ch\u1ee9ng minh \u0111\u1ea7y \u0111\u1ee7 tr\u1ea1ng th\u00e1i t\u1ea1i \u0111\u00fang T1, cu\u1ed1i T2 v\u00e0 m\u1ecdi gi\u00e1 tr\u1ecb trung gian.'
ca['condition_evidence']['C3']['t2_source']='https://baocaobang.vn/chu-tich-ubnd-tinh-le-hai-hoa-tham-dong-vien-khen-thuong-cac-don-vi-dia-phuong-co-thanh-tich-xuat-sa-3183927.html'
ca['condition_evidence']['C4']['07e_note']='Ch\u01b0a x\u00e1c th\u1ef1c QID ch\u1ee7 th\u1ec3 v\u00e0 hai nh\u00e2n s\u1ef1 theo b\u1eb1ng ch\u1ee9ng \u0111\u1ecbnh danh.'
ca['condition_evidence']['C5']['07e_note']='Ch\u01b0a \u0111\u1ee7 h\u1ed3 s\u01a1 \u0111\u1ed1i chi\u1ebfu t\u00ednh \u0111\u01a1n tr\u1ecb v\u00e0 tr\u1ea1ng th\u00e1i \u0111\u1ebfn cu\u1ed1i ng\u00e0y.'
for row in s[10:]:
 f=row['fact']; fid=row['fact_id']; assert f['label']=='New'
 clause=int(fid.split('-')[1]); part=int(fid.split('-')[-1])
 p=2 if clause<=11 else 3 if clause<=18 else 4
 quote=f['quote']; segment=quote.split('c\u1ee7a ',1)[1].split(' th\u00e0nh ',1)[0]
 names=re.split(r',\s*|\s+v\u00e0\s+',segment)
 names=[n.strip() for n in names if n.strip()]
 obj=f['object'].split(' (')[0]
 assert part<=len(names), (fid,names)
 assert names[part-1].casefold()==obj.casefold(), (fid,names,obj)
 others=[n for i,n in enumerate(names) if i!=part-1]
 sub=f['subject'].split(' (')[0]
 question='Ngo\u00e0i '+', '.join(n+' tr\u01b0\u1edbc s\u1eafp x\u1ebfp' for n in others)+', \u0111\u01a1n v\u1ecb c\u1ea5p t\u1ec9nh n\u00e0o c\u00f2n l\u1ea1i \u0111\u01b0\u1ee3c s\u1eafp x\u1ebfp \u0111\u1ec3 h\u00ecnh th\u00e0nh '+sub+' m\u1edbi theo Ngh\u1ecb quy\u1ebft 202/2025/QH15?'
 leak=obj.casefold()==sub.casefold()
 c5='UNVERIFIED' if leak else 'PASS'
 hh=h.get(fid,{})
 record={'fact_id':fid,'subject':f['subject'],'relation':f['relation'],'object':f['object'],'label':'New',
 'conditions':{'C1':'PASS','C2':'UNVERIFIED','C3':'N/A','C4':'UNVERIFIED','C5':c5},
 'condition_evidence':{
 'C1':{'url':url,'page':p,'article':1,'paragraph':clause,'quote':quote,'predecessors':names,'method':'\u0110\u1ed1i chi\u1ebfu tr\u1ef1c ti\u1ebfp \u1ea3nh trang PDF k\u00fd s\u1ed1, \u0111\u1ed1i chi\u1ebfu ri\u00eang ch\u1ee7 th\u1ec3 v\u00e0 \u0111\u1ed1i t\u01b0\u1ee3ng.'},
 'C2':{'reason':'Ngh\u1ecb quy\u1ebft hi\u1ec7u l\u1ef1c 12/06/2025, ch\u00ednh quy\u1ec1n ho\u1ea1t \u0111\u1ed9ng 01/07/2025; ch\u01b0a x\u00e1c minh \u00e1nh x\u1ea1 v\u00e0 statement t\u1ea1i T1; ng\u00e0y hi\u1ec7u l\u1ef1c ri\u00eang fact ch\u01b0a ch\u1ed1t.','revisions':hh.get('historical_revisions',[]),'mapping':hh.get('relation_mapping_status','unresolved')},
 'C3':{'reason':'Nh\u00e3n fact New.'},
 'C4':{'reason':'ID nghi\u00ean c\u1ee9u ph\u00e2n bi\u1ec7t vai tr\u00f2, ch\u01b0a ch\u1ee9ng minh \u00e1nh x\u1ea1 QID v\u00e0 danh t\u00ednh t\u1ec9nh c\u0169/m\u1edbi.','subject_temp_id':f.get('subject_temp_id'),'object_temp_id':f.get('object_temp_id'),'subject_status':hh.get('subject_status'),'object_status':hh.get('object_status')},
 'C5':{'reason':'\u0110\u00e3 lo\u1ea1i tr\u1eeb to\u00e0n b\u1ed9 ti\u1ec1n nhi\u1ec7m kh\u00e1c; t\u00ean \u0111\u00e1p \u00e1n xu\u1ea5t hi\u1ec7n trong t\u00ean ch\u1ee7 th\u1ec3 n\u00ean ch\u01b0a ch\u1ee9ng minh kh\u00f4ng l\u1ed9 \u0111\u00e1p \u00e1n.' if leak else '\u0110\u1ed1i chi\u1ebfu \u0111\u1ea7y \u0111\u1ee7 ti\u1ec1n nhi\u1ec7m v\u00e0 lo\u1ea1i tr\u1eeb t\u1ea5t c\u1ea3 \u0111\u01a1n v\u1ecb kh\u00e1c; c\u00e2u h\u1ecfi kh\u00f4ng ch\u1ee9a t\u00ean \u0111\u00e1p \u00e1n.','question':question,'predecessors':names,'page':p}},
 'verdict':'UNVERIFIED','work_status':'checked','pdf_page':p,'pdf_clause':clause,'source_effective_date':'2025-06-12','operation_date':'2025-07-01','relation_effective_date':None}
 v.append(record)
assert len(v)==30 and [x['fact_id'] for x in v]==[x['fact_id'] for x in s]
with (out/'verdicts.jsonl').open('x',encoding='utf-8',newline='\n') as z:
 for x in v: z.write(json.dumps(x,ensure_ascii=False)+'\n')
deep=[]
for fid in ['S2-01-part-1','S2-08-part-1','S2-08-part-2']:
 x=h[fid]
 deep.append({k:x.get(k) for k in ['fact_id','subject_status','object_status','subject_qid','object_qid','relation_mapping_status','current_p1365_candidates','historical_revisions','historical_evidence_limit']})
deep[0]['07e_attempt']='M\u1edf oldid 2269795773 qua web tr\u1ea3 Internal Error; ch\u1ec9 k\u1ebf th\u1eeba revision do 03B l\u01b0u, ch\u01b0a x\u00e1c minh n\u1ed9i dung l\u1ecbch s\u1eed.'
deep[1]['07e_attempt']='T\u00ecm QID Nam \u0110\u1ecbnh v\u00e0 Ninh B\u00ecnh tr\u00ean Wikidata: k\u1ebft qu\u1ea3 tr\u00f9ng t\u00ean c\u00f3 Q33682 v\u00e0 Q33929 l\u00e0 th\u00e0nh ph\u1ed1, kh\u00f4ng ph\u1ea3i t\u1ec9nh; kh\u00f4ng d\u00f9ng l\u00e0m QID t\u1ec9nh.'
deep[2]['07e_attempt']='Ki\u1ec3m tra \u1ee9ng vi\u00ean v\u00e0 revision \u0111\u01b0\u1ee3c l\u01b0u \u1edf 03B; ch\u01b0a x\u00e1c minh n\u1ed9i dung l\u1ecbch s\u1eed t\u1ea1i T1 qua c\u00f4ng c\u1ee5 web.'
(out/'wikidata_attempts.json').write_text(json.dumps(deep,ensure_ascii=False,indent=2),encoding='utf-8')
counts={k:dict(collections.Counter(x['conditions'][k] for x in v)) for k in ['C1','C2','C3','C4','C5']}
status=dict(collections.Counter(x['work_status'] for x in v)); verdict=dict(collections.Counter(x['verdict'] for x in v))
stats={'sample_size':30,'work_status':status,'verdict':verdict,'conditions':counts,'missing_t1_wikidata_new':29,'missing_verified_identity':30,'n_decided':0,'decision_coverage':0.0,'pass_rate':None,'wilson_95':None,'projected_yield':None}
(out/'statistics.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf-8')
inputs=[sample,prev,hist,manifest,pdf,'data/week5/runs/prompt07d_20261209/nq202_page2.png','data/week5/runs/prompt07d_20261209/nq202_page3.png','data/week5/runs/prompt07d_20261209/nq202_page4.png']
m={'seed':20261204,'sample_order':[x['fact_id'] for x in s],'input_sha256':{p:sha(p) for p in inputs},'universe_hash_note':'Xem manifest 07A cho universe ngu\u1ed3n 2; kh\u00f4ng thay universe 07B.','statistics':stats}
(out/'manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
for x in v[10:]: print(x['fact_id'],x['subject'],x['object'],x['conditions']['C5'])
print(json.dumps(stats,ensure_ascii=False))

