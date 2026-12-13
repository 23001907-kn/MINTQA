"""Source 1 batch staging. Does not change candidates, sampling or reports."""
import csv,json,re,pathlib,hashlib,collections,unicodedata,argparse,sys
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from scripts.week5_source1_02a import extract_collective_whole,extract_explicit_whole_list,extract_whole_and_remainder,extract_strict_partial
P=ROOT/'data/week5';B=P/'runs/week5_completion_20261213'
def norm(s):
 s=unicodedata.normalize('NFC',str(s or '')).casefold()
 return ' '.join(s.split())
def objname(s): return norm(re.sub(r'\s*\(trước sắp xếp;.*$','',s,flags=re.I))
def read(p):
 with p.open(encoding='utf8') as f:return [json.loads(x) for x in f if x.strip()]
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--out',required=True,type=pathlib.Path);args=parser.parse_args()
 out=args.out.resolve()
 if out.exists():raise FileExistsError(str(out))
 out.mkdir(parents=True)
 with (P/'work/source1_clauses.csv').open(encoding='utf-8-sig',newline='') as f: clauses=list(csv.DictReader(f))
 facts=read(B/'candidate_facts.jsonl')
 assert clauses and len({(x['resolution'],x['clause']) for x in clauses})==len(clauses)
 assert {x['resolution'] for x in clauses}=={str(i) for i in range(1654,1688)}
 funcs=[('collective_whole',extract_collective_whole),('whole_explicit',extract_explicit_whole_list),('whole_remainder',extract_whole_and_remainder),('strict_partial',extract_strict_partial)]
 groups=collections.defaultdict(list)
 for f in facts:
  if f.get('source_id')!='1' or f.get('relation')!='hình thành từ':continue
  m=re.match(r'^(?:S1-)?(16\d\d)-(?:1-)?(\d{3})(?:-|$)',f['fact_id'],re.I)
  if m:groups[(m.group(1),int(m.group(2)))].append(f)
 rows=[];tot=collections.Counter();by=collections.defaultdict(collections.Counter)
 for c in clauses:
  n=c['resolution'];k=int(c['clause']);q=c['quote'];found=groups[(n,k)];picks=[]
  for name,fn in funcs:
   try:v=fn(q)
   except Exception as exc: v=None;tot['parser_exceptions']+=1
   if v:
    picks=[{'object':x[0],'scope':x[1]} for x in v];pattern=name;break
  else:pattern=None
  names={objname(x.get('object')) for x in found}
  for x in picks:x['possible_existing_name_match']=objname(x['object']) in names
  # A name match is explicitly not an identity or dedup decision.
  unlinked=[x for x in picks if not x['possible_existing_name_match']]
  flags={'partial':'một phần' in norm(q),'remainder':'phần còn lại' in norm(q),'reference':bool(re.search(r'khoản\s+\d+',q,re.I)),'quarantine_known_conflict':n=='1679' and k in (3,7)}
  status='SOURCE_CONFLICT' if flags['quarantine_known_conflict'] else 'PROPOSAL_REVIEW_REQUIRED' if picks else 'PARSER_NO_COVERAGE'
  row={'resolution':n,'clause':k,'province':c['province'],'subject_candidate':c['subject_candidate'],'transcript_quote':q,'source_url':c['url'],'signed_pdf':str((P/'runs/prompt02a_20261208/signed_resolutions'/f'{n}.pdf').relative_to(ROOT)),'existing_fact_ids':[x['fact_id'] for x in found],'parser_pattern':pattern,'proposals':picks,'potential_missing_by_name_only':unlinked,'risks':flags,'status':status,'source_status':'TRANSCRIPT_ONLY_NOT_PDF_VERIFIED','is_new_verified_fact':False}
  rows.append(row);tot[status]+=1;tot['proposals']+=len(picks);tot['potential_missing_by_name']+=len(unlinked)
  by[n]['clauses']+=1;by[n][status]+=1;by[n]['clauses_without_id_link']+=not bool(found);by[n]['potential_missing_by_name']+=len(unlinked)
 with (out/'clause_queue.jsonl').open('x',encoding='utf8',newline='\n') as f:
  for row in rows:f.write(json.dumps(row,ensure_ascii=False)+'\n')
 summary={'input_clause_sha256':hashlib.sha256((P/'work/source1_clauses.csv').read_bytes()).hexdigest(),'input_candidates_sha256':hashlib.sha256((B/'candidate_facts.jsonl').read_bytes()).hexdigest(),'input_count':len(clauses),'source_count':len(by),'totals':dict(tot),'by_resolution':{k:dict(v) for k,v in sorted(by.items())},'warning':'Parser/text outputs are unverified proposals; candidate name comparison is not identity or semantic dedup. Some existing IDs do not encode clause, so no-ID-link is not proof of missing facts. Known 1679 conflict is quarantined. No universe or samples changed.'}
 (out/'staging_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
 print(json.dumps({'clauses':len(rows),'sources':len(by),'totals':dict(tot)},ensure_ascii=False))
if __name__=='__main__':main()
