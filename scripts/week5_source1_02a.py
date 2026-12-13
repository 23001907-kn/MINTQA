"""Conservative source-1 coverage and strictly scoped partial-area extraction.

Creates files only in an existing, separate run directory, using exclusive writes.
No network, QID inference, legal-effective-date inference, or benchmark approval.
"""
import argparse,csv,hashlib,json,re,unicodedata
from collections import Counter,defaultdict
from pathlib import Path
from src.week5_pipeline import adapt,REQUIRED,load_temp_registry,save_temp_registry,allocate_temp_id

ROOT=Path(__file__).resolve().parents[1]
PARTIAL_RE=re.compile(r'^Sắp xếp toàn bộ diện tích tự nhiên,\s*quy mô dân số của (xã|phường|thị trấn) ([^,()]+?) và (một phần diện tích tự nhiên,\s*quy mô dân số của) (xã|phường|thị trấn) ([^,()]+?) thành (?:xã|phường|đặc khu)\b',re.I)

def normalized(s): return ' '.join(unicodedata.normalize('NFC',s).split())
def extract_explicit_whole_list(quote):
 """Accept only complete lists where each old unit has an explicit type."""
 q=normalized(quote)
 m=re.fullmatch(r'Sắp xếp toàn bộ diện tích tự nhiên,?\s*quy mô dân số của (.+?) thành (xã|phường) mới có tên gọi là (xã|phường) ([^.]+?)\s*\.?',q,re.I)
 if not m or m.group(2).casefold()!=m.group(3).casefold():return None
 body=m.group(1)
 if re.search(r'\b(?:một phần|phần còn lại|sau khi|các)\b|[();:0-9]',body,re.I):return None
 parts=re.split(r',\s*|\s+và\s+',body)
 if len(parts)<2:return None
 out=[]
 for part in parts:
  unit=re.fullmatch(r'(xã|phường|thị trấn)\s+([^,]+)',part,re.I)
  if not unit or re.search(r'\b(?:và|của|xã|phường|thị trấn|thành)\b',unit.group(2),re.I):return None
  name=unit.group(1)+' '+unit.group(2).strip()
  out.append((name,'toàn bộ diện tích tự nhiên và quy mô dân số'))
 return out if len({x[0].casefold() for x in out})==len(out) else None

def extract_collective_whole(quote):
 """Extract a homogeneous whole-unit list; independently verify against PDF."""
 q=normalized(quote)
 m=re.fullmatch(r'Sắp xếp toàn bộ diện tích tự nhiên,\s*quy mô dân số của các (xã|phường) (.+?) thành (xã|phường) mới có tên gọi là (xã|phường) (.+?)\s*\.?',q,re.I)
 if not m:return None
 kind,body,_,_,_=m.groups()
 if re.search(r'\b(?:một phần|phần còn lại|toàn bộ diện tích|sau khi|xã|phường|thị trấn)\b',body,re.I):return None
 parts=re.split(r',\s*|\s+và\s+',body)
 if len(parts)<2 or any(not x.strip() or re.search(r'\d|[;:]|\b(?:và|của|các)\b',x,re.I) for x in parts):return None
 if any(x.count('(')!=x.count(')') for x in parts):return None
 return [(kind+' '+x.strip(),'toàn bộ',kind+' '+x.strip()) for x in parts]

def extract_whole_and_remainder(quote):
 """Accept exactly one whole unit and one remainder with explicit references.

 Return None for any extra units, partial area or syntactic uncertainty.
 This function never asserts that the supplied text was verified against a PDF.
 """
 q=normalized(quote)
 m=re.fullmatch(r'Sắp xếp toàn bộ diện tích tự nhiên,\s*quy mô dân số của (xã|phường|thị trấn) ([^,()]+?) và phần còn lại của (xã|phường|thị trấn) ([^,()]+?) sau khi sắp xếp theo quy định tại (khoản [0-9]+(?:, khoản [0-9]+)*) Điều này thành (xã|phường) mới có tên gọi là (xã|phường) ([^.]+?)\s*\.?',q,re.I)
 if not m:return None
 kind1,name1,kind2,name2,refs,_,_,_=m.groups()
 for v in (name1,name2):
  if not v.strip() or re.search(r'\b(?:và|của|các|một phần|phần còn lại|xã|phường|thị trấn)\b|[0-9;:]',v,re.I):return None
 return [(kind1+' '+name1,'toàn bộ diện tích tự nhiên và quy mô dân số'),(kind2+' '+name2,'phần còn lại sau '+refs)]

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def readcsv(path):
 with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def extract_strict_partial(quote):
 m=PARTIAL_RE.match(normalized(quote))
 if not m:return None
 a,an,marker,b,bn=m.groups()
 # Refuse hidden extra units or references; leave the whole clause to review.
 for name in (an,bn):
  if re.search(r'\b(?:và|các|của|một phần|phần còn lại|sau khi|điều này|xã|phường|thị trấn)\b',name,re.I):return None
  if not name.strip() or any(ch.isdigit() for ch in name):return None
 return [(a+' '+an,'toàn bộ',a+' '+an),(b+' '+bn,'một phần',marker+' '+b+' '+bn)]

def registry_for_run(previous_path):
 # Explicit previous immutable registry is required; no name-only allocation.
 if previous_path is None: raise ValueError('previous registry must be explicitly supplied; no automatic ID allocation')
 return load_temp_registry(previous_path)

def extend_source1_registry(previous_path, entries):
    """Reuse persisted reviewed identities; never infer identity from a name."""
    registry=registry_for_run(previous_path)
    keyed=[]
    for entry in entries:
        required=('resolved_identity_key','name','jurisdiction','role','source_url','identity_evidence')
        if any(not isinstance(entry.get(k),str) or not entry[k].strip() for k in required):
            raise ValueError('resolved identity, context, source URL and evidence required')
        if entry['role'] not in ('old','new','unchanged') or entry.get('identity_verified') is not True:
            raise ValueError('identity must be explicitly resolved; names alone are not sufficient')
        attrs={k:entry[k] for k in ('name','jurisdiction','role')}
        keyed.append((entry['resolved_identity_key'],entry,attrs))
    for key,entry,attrs in sorted(keyed,key=lambda x:x[0]):
        if key in registry and registry[key].get('identity_attributes') != attrs:
            raise ValueError('identity key has conflicting or missing reviewed context')
        allocate_temp_id(registry,key,entry['identity_evidence'])
        registry[key]['identity_attributes']=attrs
        registry[key].setdefault('source_urls',[])
        if entry['source_url'] not in registry[key]['source_urls']:
            registry[key]['source_urls'].append(entry['source_url']); registry[key]['source_urls'].sort()
    return registry

def write_jsonl(path,rows):
 with path.open('x',encoding='utf8',newline='\n') as f:
  for row in rows:f.write(json.dumps(row,ensure_ascii=False)+'\n')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--run-id',required=True);a=ap.parse_args()
 if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,63}',a.run_id):ap.error('invalid run ID')
 base=ROOT/'data/week5'; run=base/'runs'/a.run_id
 if not run.is_dir():raise ValueError('run directory must already exist')
 for name in ['source1_candidates.jsonl','clause_review.jsonl','manifest_02a.json']:
  if (run/name).exists():raise FileExistsError(str(run/name))
 clauses=readcsv(base/'work/source1_clauses.csv'); unprocessed=readcsv(base/'work/source1_origin_unresolved.csv')
 existing1=readcsv(base/'work/source1_parent_candidates.csv');existing2=readcsv(base/'work/source1_origin_candidates.csv')
 manifest=json.loads((base/'source1/manifest.json').read_text(encoding='utf8')); normmap={(r['resolution'],r['clause']):r for r in clauses}
 if len(normmap)!=len(clauses):raise ValueError('duplicate clause key')
 if len({(r['resolution'],r['clause']) for r in unprocessed})!=len(unprocessed):raise ValueError('duplicate unresolved clause')
 if set(x['resolution'] for x in manifest)!=set(str(i) for i in range(1654,1688)):raise ValueError('expected 34 unique resolutions')
 texts={};sources=[]
 for m in manifest:
  n=m['resolution'];path=base/'source1'/f'{n}.txt';content=path.read_text(encoding='utf8'); texts[n]=normalized(content)
  sub=[x for x in clauses if x['resolution']==n]; provinces=sorted({x['province'] for x in sub})
  h=normalized(content).casefold(); number_present=(n in content); section1=bool(re.search(r'Điều\s*1\s*[.:]',content,re.I));section2=bool(re.search(r'Điều\s*2\s*[.:]',content,re.I))
  effective_statement=('có hiệu lực' in h and ('ngày được thông qua' in h or 'ngày được quốc hội' in h))
  sources.append({'resolution':n,'province':provinces[0] if len(provinces)==1 else None,'transcript_url':m['url'],'transcript_path':str(path.relative_to(ROOT)),'sha256':sha(path),'number_found':number_present,'article1_found':section1,'article2_found':section2,'effective_phrase_found':effective_statement,'review_note':'transcript checked mechanically; original signed legal document and fact dates require independent verification'})
 old_ids={r['fact_id'] for r in existing1+existing2}; original_run=base/'runs/prompt01_20261208_final/facts.jsonl'
 baseline=[]
 with original_run.open(encoding='utf8') as f:
  for line in f:
   obj=json.loads(line)
   if obj['source_id']=='1':baseline.append(obj)
 if {x['fact_id'] for x in baseline}!=old_ids or len(baseline)!=len(old_ids):raise ValueError('baseline IDs differ from original source1 CSVs')
 reviews=[];additional=[];stats=defaultdict(Counter)
 for r in clauses:stats[r['resolution']]['clauses']+=1
 for r in existing1:stats[r['fact_id'].split('-')[1]]['parent_existing']+=1
 for r in existing2:stats[r['fact_id'].split('-')[1]]['origin_existing']+=1
 for row in unprocessed:
  n,k=row['resolution'],row['clause']; quote=normalized(row['quote']); found=quote in texts[n]
  record={'resolution':n,'clause':k,'old_reason':row['reason'],'quote':row['quote'],'doc_url':row['doc_url'],'source_match_normalized':found,'classification':None,'status':'needs_review','reason':None,'fact_ids':[]}
  clause=normmap[(n,k)];q=quote.casefold()
  if 'một phần' in q or 'phần còn lại' in q:record['classification']='partial_or_remainder'
  elif q.startswith('đổi tên'):record['classification']='rename_identity_review'
  else:record['classification']='complex_or_text_artifact'
  if not found:record['reason']='quote_not_found_in_stored_transcript'
  elif not clause['subject_candidate']:record['reason']='subject_unresolved_or_rename_identity_not_decided'
  else:
   extracted=extract_strict_partial(quote)
   if extracted is None:record['reason']='multiple_or_ambiguous_structures_require_manual_review'
   else:
    for i,(old,scope,evidence) in enumerate(extracted,1):
     fid=f'S1-{n}-{int(k):03d}-partial02a-{i}'
     if fid in old_ids:raise ValueError('new id duplicates input '+fid)
     raw={'fact_id':fid,'source_id':'1','domain':'hành chính','label':'New_candidate','subject':clause['subject_candidate']+' ('+clause['province']+', mới 2025)','subject_qid':'','relation':'hình thành từ','object':old+' (trước sắp xếp; cần định danh)','object_qid':'','effective_date':'','passed_date':'','doc_url':row['doc_url'],'quote':row['quote'],'check_result':'not_checked'}
     f=adapt(raw,'source1_origin',int(k)+1,'source1_origin_unresolved.csv')
     f.input_row=next(j for j,x in enumerate(unprocessed,2) if x['resolution']==n and x['clause']==k)
     f.provenance[0]['input_row']=f.input_row;f.provenance[0]['source_clause']=k;f.provenance[0]['contribution_scope']=scope;f.provenance[0]['contribution_text']=evidence;f.provenance[0]['resolution']=n
     f.review_reasons.append('partial_area_relation_and_identity_need_review')
     additional.append(f.model_dump(mode='json'));record['fact_ids'].append(fid);old_ids.add(fid)
    record['status']='extracted_provisional';record['reason']='strict pattern only; fact, identity and partial contribution unverified'
  stats[n][record['status']]+=1;reviews.append(record)
 if len(reviews)!=len(unprocessed):raise ValueError('unresolved coverage mismatch')
 for s in sources:s.update(stats[s['resolution']]);s['new_origin_candidates']=2*s.get('extracted_provisional',0)
 inputpaths=[base/'work'/n for n in ('source1_clauses.csv','source1_origin_unresolved.csv','source1_parent_candidates.csv','source1_origin_candidates.csv')]+[original_run,base/'source1/manifest.json']
 metadata={'input_sha256':{str(p.relative_to(ROOT)):sha(p) for p in inputpaths},'sources':sources,'unresolved_input':len(unprocessed),'processed':sum(x['status']=='extracted_provisional' for x in reviews),'out_of_scope':0,'needs_review':sum(x['status']=='needs_review' for x in reviews),'baseline_source1_rows':len(baseline),'new_candidate_rows':len(additional),'candidate_rows_total':len(baseline)+len(additional),'verified_facts_added':0,'qa_eligible_added':0,'source_assurance':'stored transcripts only mechanically checked; legal source and full source coverage remain unverified','new_provenance':'original quote, source URL, clause number, original row, scope text; all provisional'}
 write_jsonl(run/'source1_candidates.jsonl',baseline+additional);write_jsonl(run/'clause_review.jsonl',reviews)
 with (run/'manifest_02a.json').open('x',encoding='utf8') as f:json.dump(metadata,f,ensure_ascii=False,indent=2)
 print(json.dumps({k:v for k,v in metadata.items() if k not in ('sources','input_sha256')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()


