"""Compare stored clause transcripts with original Government Gazette text; diagnostics only."""
import pathlib,csv,re,json,hashlib,unicodedata,difflib,collections,sys,argparse
try:import fitz
except ImportError:raise SystemExit('Run with system Python containing PyMuPDF')
ROOT=pathlib.Path(__file__).resolve().parents[1];D=ROOT/'data/week5/work/source1_batch_stage_20261213_v2';F=['congbao_801_802.pdf','congbao_803_804.pdf','congbao_805_806.pdf']; ap=argparse.ArgumentParser(); ap.add_argument('--out',type=pathlib.Path,required=True); args=ap.parse_args(); OUT=args.out; OUT.mkdir(parents=True,exist_ok=False)
def norm(s):return ' '.join(re.findall(r'[^\W_]+',unicodedata.normalize('NFC',s).casefold(),flags=re.UNICODE))
documents={}
for f in F:
 with fitz.open(D/f) as doc:
  pages=[p.get_text() for p in doc];whole='\n'.join(pages)
 pattern=r'Số:\s*(16(?:5[4-9]|[6-7][0-9]|8[0-7]))\s*/NQ'
 starts=list(re.finditer(pattern,whole))
 for i,m in enumerate(starts):
  n=m.group(1); end=starts[i+1].start() if i+1<len(starts) else len(whole);segment=whole[m.start():end]
  a=re.search(r'Điều\s*1\.',segment);b=re.search(r'Điều\s*2\.',segment)
  if not a or not b or b.start()<=a.start():raise ValueError((n,'articles not found'))
  text=segment[a.end():b.start()]
  text=re.sub(r'(?m)^\s*CÔNG BÁO/Số[^\n]*',' ',text)
  text=re.sub(r'(?m)^\s*\d+\s*$',' ',text)
  text=re.sub(r'(?m)^\s*(?:Người ký:|Email:|Cơ quan:|Thời gian ký:)[^\n]*', ' ', text)
  chunks=list(re.finditer(r'(?m)^\s*(\d{1,3})\.\s+',text))
  blocks={}
  for j,x in enumerate(chunks):
   k=int(x.group(1)); stop=chunks[j+1].start() if j+1<len(chunks) else len(text)
   if k in blocks:raise ValueError((n,k,'duplicate'))
   blocks[k]=text[x.end():stop].strip()
  documents[n]={'file':f,'clauses':blocks,'pdf_sha256':hashlib.sha256((D/f).read_bytes()).hexdigest()}
assert set(documents)=={str(i) for i in range(1654,1688)}
with (ROOT/'data/week5/work/source1_clauses.csv').open(encoding='utf-8-sig',newline='') as f: old=list(csv.DictReader(f))
rows=[];by=collections.defaultdict(collections.Counter)
for r in old:
 n=r['resolution'];k=int(r['clause']);actual=documents[n]['clauses'].get(k)
 if actual is None:score=None;label='OFFICIAL_CLAUSE_NOT_FOUND'
 else:
  a=norm(r['quote']);b=norm(actual);score=round(difflib.SequenceMatcher(None,a,b,autojunk=False).ratio(),5)
  label='TEXT_MATCH_EXACT' if a==b else 'TEXT_SIMILAR_REVIEW' if score>=0.95 else 'TEXT_DIFFERENCE_REVIEW'
  if n=='1679' and k in (3,7):label='KNOWN_SOURCE_CONFLICT'
 row={'resolution':n,'clause':k,'status':label,'similarity':score,'official_gazette_file':documents[n]['file'],'official_gazette_pdf_sha256':documents[n]['pdf_sha256'],'official_clause_text':actual,'stored_clause_text':r['quote'],'subject_candidate':r['subject_candidate'],'caveat':'String similarity is a triage signal, not proof of factual equivalence or identity.'}
 rows.append(row);by[n][label]+=1
for n,d in documents.items():
 stored={int(x['clause']) for x in old if x['resolution']==n}
 for k,t in d['clauses'].items():
  if k not in stored:
   by[n]['EXTRA_OFFICIAL_CLAUSE']+=1
   rows.append({'resolution':n,'clause':k,'status':'EXTRA_OFFICIAL_CLAUSE','similarity':None,'official_gazette_file':d['file'],'official_clause_text':t,'caveat':'Potential summary, adjustment, special district, or clause omitted from old table; needs human scope review.'})
with (OUT/'gazette_clause_comparison.jsonl').open('x',encoding='utf8',newline='\n') as f:
 for x in rows:f.write(json.dumps(x,ensure_ascii=False)+'\n')
result={'documents':len(documents),'gazette_clause_counts':{n:len(d['clauses']) for n,d in sorted(documents.items())},'old_count':len(old),'status':dict(collections.Counter(x['status'] for x in rows)),'by_resolution':{n:dict(v) for n,v in sorted(by.items())},'limitations':'Automatic string comparison only; false positives and false negatives possible; summary and administrative adjustments included; no fact, identity, effective date, or legal-version decision.'}
(OUT/'gazette_comparison_summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps({k:result[k] for k in ['documents','old_count','status']},ensure_ascii=False))
