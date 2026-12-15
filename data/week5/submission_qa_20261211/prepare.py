import collections,datetime,json,pathlib,re,shutil
P=pathlib.Path('data/week5/submission_qa_20261211');old=pathlib.Path('data/week5/recovery_20261211')
for n in ['candidate_facts.jsonl','popularity_results.jsonl']:
 with (old/n).open('rb') as a,(P/n).open('xb') as b:shutil.copyfileobj(a,b)
def read(p):
 with p.open(encoding='utf8') as f:return [json.loads(x) for x in f if x.strip()]
facts=read(P/'candidate_facts.jsonl');idx=json.loads(pathlib.Path('data/week5/runs/prompt02a_20261208/official_legal_sources.json').read_text(encoding='utf8'));out=[];unmapped=[]
for src in idx['sources']:
 res=str(src['resolution']); p=pathlib.Path('data/week5/source1')/(res+'.txt');text=p.read_text(encoding='utf8') if p.exists() else ''
 matching=[x for x in facts if '1' in x['source_ids'] and (str(x['fact_id']).startswith(res+'-') or any(str(z.get('resolution',''))==res for z in x.get('provenance',[]) if isinstance(z,dict)))]
 terms=[]
 for line in text.splitlines():
  if re.search(r'hiệu lực thi hành|hoạt động từ ngày|tiếp tục hoạt động',line,re.I):terms.append(line.strip())
 reg=src.get('registry_text','');date=re.search(r'Ngày ban hành\s+(\d{2}-\d{2}-\d{4})',reg)
 out.append({'resolution':res,'registry_url':src.get('registry_url'),'pdf_url':src.get('pdf_url'),'source_text':str(p) if p.exists() else None,'passed_or_issued_date_registry':date.group(1) if date else None,'document_effective_clause':next((v for v in terms if 'có hiệu lực thi hành từ ngày được thông qua' in v.lower()),None),'operation_clause':next((v for v in terms if 'hoạt động từ ngày' in v.lower()),None),'clauses_found':terms,'fact_ids':[x['fact_id'] for x in matching],'note':'Text registry and clause only; no automatic fact-level date assignment; verify source mapping and relation semantics.'})
allids={y for x in out for y in x['fact_ids']};unmapped=[x['fact_id'] for x in facts if '1' in x['source_ids'] and x['fact_id'] not in allids]
(P/'source1_legal_date_audit.json').write_text(json.dumps({'documents':out,'unmapped_fact_ids':unmapped},ensure_ascii=False,indent=2)+'\n',encoding='utf8')
by=collections.Counter()
for x in facts:
 for sid,v in x.get('checks_by_source',{}).items():
  s=json.dumps(v,ensure_ascii=False).lower()
  for name,pattern in [('qid',r'qid'),('identity',r'identit|định danh'),('history',r'wikidata|revision|lịch sử|\bt1\b|\bt₁\b'),('effective_date',r'effective|date|ngày'),('old_new',r'old|new|cũ|mới|t2|t₂'),('single_value',r'single|duy nhất|một giá trị')]:
   if re.search(pattern,s):by[name]+=1
(P/'sample_blocker_scan.json').write_text(json.dumps({'method':'keyword scan of existing verdict records; overlapping categories; not an adjudicated blocker count','counts':by},ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print('documents',len(out),'mapped_ids',len(allids),'unmapped_ids',len(unmapped),'effective_clauses',sum(x['document_effective_clause'] is not None for x in out),'operation_clauses',sum(x['operation_clause'] is not None for x in out))