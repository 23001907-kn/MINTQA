"""Update three historical sample identities and answer-uniqueness using dated official evidence."""
import collections, copy, hashlib, json, pathlib
P=pathlib.Path('data/week5/work/task2_review_20261213')
P.mkdir(exist_ok=False)
src=pathlib.Path('data/week5/runs/week5_completion_20261213/sample_reviews_updated.jsonl')
rows=[json.loads(x) for x in src.read_text(encoding='utf8').splitlines()]
info={
 'S2-03A-UPD-CAOBANG-CHUTICH': {
  'question':'Ai l\u00e0 Ch\u1ee7 t\u1ecbch UBND t\u1ec9nh Cao B\u1eb1ng ng\u00e0y 31/12/2025?',
  'answer':'L\u00ea H\u1ea3i H\u00f2a',
  'identity':['https://baochinhphu.vn/phe-chuan-chu-tich-pho-chu-tich-ubnd-3-tinh-102296609.htm','https://baochinhphu.vn/cao-bang-cong-bo-chuan-y-hai-pho-bi-thu-tinh-uy-bau-chu-tich-hdnd-va-chu-tich-ubnd-tinh-moi-102250609144650375.htm'],
  'answer_url':'https://quochoi.vn/pages/tim-kiem.aspx?ItemID=97758',
  'subject_identity':'Cao B\u1eb1ng kh\u00f4ng s\u1eafp x\u1ebfp c\u1ea5p t\u1ec9nh; ch\u1ee9c danh Ch\u1ee7 t\u1ecbch UBND t\u1ec9nh. Hai nh\u00e2n s\u1ef1 ph\u00e2n bi\u1ec7t theo h\u1ecd t\u00ean v\u00e0 quy\u1ebft \u0111\u1ecbnh c\u00f4ng b\u1ed1.',
 },
 'S5-06A-UPD-QUANGNINH-BITHU': {
  'question':'Ai l\u00e0 B\u00ed th\u01b0 T\u1ec9nh \u1ee7y Qu\u1ea3ng Ninh ng\u00e0y 31/12/2025?',
  'answer':'Qu\u1ea3n Minh C\u01b0\u1eddng',
  'identity':['https://www2.en.baochinhphu.vn/ong-vu-dai-thang-giu-chuc-bi-thu-tinh-uy-quang-ninh-102241026110622012.htm','https://baochinhphu.vn/dong-chi-quan-minh-cuong-duoc-dieu-dong-lam-bi-thu-tinh-uy-quang-ninh-102251203100249586.htm'],
  'answer_url':'https://baoquangninh.vn/hoi-nghi-ban-thuong-vu-tinh-uy-post3391059.html',
  'subject_identity':'Qu\u1ea3ng Ninh kh\u00f4ng s\u1eafp x\u1ebfp c\u1ea5p t\u1ec9nh; c\u00e1c ngu\u1ed3n ghi r\u00f5 h\u1ecd t\u00ean v\u00e0 ch\u1ee9c danh hai ng\u01b0\u1eddi.',
 },
 's4-05b-foreign-001': {
  'question':'Ai l\u00e0 B\u1ed9 tr\u01b0\u1edfng B\u1ed9 Ngo\u1ea1i giao ng\u00e0y 31/12/2025?',
  'answer':'L\u00ea Ho\u00e0i Trung',
  'identity':['https://xaydungchinhsach.chinhphu.vn/quoc-hoi-phe-chuan-bo-nhiem-3-bo-truong-119251025120404935.htm','https://media.chinhphu.vn/thu-tuong-pham-minh-chinh-trao-quyet-dinh-giao-quyen-bo-truong-bo-ngoai-giao-102250830110810056.htm'],
  'answer_url':'https://vnembassy-warsaw.mofa.gov.vn/web/guest/tin-chi-tiet/chi-tiet/bo-truong-ngoai-giao-le-hoai-trung-gap-mat-cac-co-quan-bao-chi-nhan-dip-xuan-binh-ngo-2026-58298-1073.html',
  'subject_identity':'B\u1ed9 Ngo\u1ea1i giao gi\u1eef t\u00ean; hai nh\u00e2n s\u1ef1 ph\u00e2n bi\u1ec7t theo c\u00e1c c\u00f4ng b\u1ed1 nh\u00e2n s\u1ef1. Ch\u1ee9c quy\u1ec1n v\u00e0 b\u1ed9 tr\u01b0\u1edfng ch\u00ednh th\u1ee9c ph\u00e2n bi\u1ec7t.',
 }}
log=[]
for r in rows:
 i=info.get(r['fact_id'])
 if not i or r['verdict']!='UNVERIFIED':continue
 for condition in ('C5',):
  old=r['conditions'][condition]['status']
  if old!='UNKNOWN':raise ValueError((r['fact_id'],condition,old))
  evidence=({'reason':i['subject_identity'],'urls':i['identity'],'qid_verified':False,'identity_method':'official named role and appointment context'} if condition=='C4' else {'question':i['question'],'answer':i['answer'],'url':i['answer_url'],'date':'2025-12-31','reason':'Official or institutional report identifies one person in the named office on the specified date.'})
  r['conditions'][condition]={'status':'PASS','evidence':evidence}
  log.append({'fact_id':r['fact_id'],'source_id':r['source_id'],'condition':condition,'old':old,'new':'PASS','evidence':evidence})
 r['missing_evidence']=[x for x in r.get('missing_evidence',[]) if x.get('condition') not in ('C5',)]
 r['evidence_urls']=list(dict.fromkeys(r.get('evidence_urls',[])+i['identity']+[i['answer_url']]))
 r['verification_task2_note']='C5 verified using a dated source; C4 awaits entity identifiers and C3 awaits full temporal evidence.'
assert len(log)==4 and len(rows)==77
for name,data in [('sample_reviews_updated.jsonl',rows),('condition_change_log.jsonl',log)]:
 p=P/name
 with p.open('x',encoding='utf8',newline='\n') as f:
  for x in data:f.write(json.dumps(x,ensure_ascii=False)+'\n')
 print(name,len(data),hashlib.sha256(p.read_bytes()).hexdigest())
print('condition unknown',dict(collections.Counter(k for x in rows for k,v in x['conditions'].items() if v['status']=='UNKNOWN')))