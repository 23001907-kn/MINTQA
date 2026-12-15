"""Recheck source 3 sample triples against preserved official merger evidence."""
import hashlib,json,pathlib,unicodedata
P=pathlib.Path('data/week5/work/task2_source3_20261213');P.mkdir(exist_ok=False)
reviews=pathlib.Path('data/week5/work/task2_review_20261213/sample_reviews_updated.jsonl')
source=pathlib.Path('data/week5/runs/prompt04d_20261209/facts_corrected.jsonl')
pdf=pathlib.Path('data/week5/runs/prompt04d_20261209/6378_TCBC_BTP_2025.pdf')
a=[json.loads(x) for x in reviews.read_text(encoding='utf8').splitlines()];facts={r['fact_id']:r for r in map(json.loads,source.read_text(encoding='utf8').splitlines())}
target={'S3-04A-NNMT-01','S3-04A-NNMT-02','S3-04B-01-02','S3-04B-02-02','S3-04B-04-02','S3-04B-05-02'}
def norm(x):return ' '.join(unicodedata.normalize('NFC',x).casefold().split())
log=[]
for r in a:
 if r['fact_id'] not in target:continue
 f=facts[r['fact_id']];q=f['quote']
 assert all(norm(f[k])==norm(r[k]) for k in ('subject','object','relation'))
 assert norm(f['subject']) in norm(q) and norm(f['object']) in norm(q)
 assert r['conditions']['C1']['status']=='UNKNOWN' and r['verdict']=='UNVERIFIED'
 agriculture=r['fact_id'].startswith('S3-04A')
 evidence={'url':f['doc_url'],'quote':q,'independent_official_pdf':'data/week5/runs/prompt04d_20261209/6378_TCBC_BTP_2025.pdf','official_pdf_sha256':hashlib.sha256(pdf.read_bytes()).hexdigest(),'official_pdf_page':[62,63],'location':'footnote 12','source_detail':'Government report on merger, corroborated by official Ministry of Justice notice quoting conclusion 121; later implementation shown in Resolution 176.','identity_scope':'Different-named predecessor only; QID and historical statement not verified.'}
 r['conditions']['C1']={'status':'PASS','evidence':evidence}
 r['missing_evidence']=[x for x in r.get('missing_evidence',[]) if x.get('condition')!='C1']
 r['evidence_urls']=list(dict.fromkeys(r.get('evidence_urls',[])+[f['doc_url'],'https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/10/6378-tcbc.pdf#page=62']))
 log.append({'fact_id':r['fact_id'],'source_id':r['source_id'],'condition':'C1','old':'UNKNOWN','new':'PASS','evidence':evidence})
assert len(log)==6 and len(a)==77
for name,rows in [('sample_reviews_updated.jsonl',a),('condition_change_log.jsonl',log)]:
 with (P/name).open('x',encoding='utf8',newline='\n') as f:
  for r in rows:f.write(json.dumps(r,ensure_ascii=False)+'\n')
 print(name,len(rows))