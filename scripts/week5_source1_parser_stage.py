"""Apply experimental parser to Gazette clauses; stage unmatched names for human review."""
import pathlib,json,re,unicodedata,collections,sys
sys.path.insert(0,str(pathlib.Path.cwd()))
from scripts.week5_source1_parser_experimental import parse,norm
P=pathlib.Path('data/week5/work/source1_batch_stage_20261213_v2');B=pathlib.Path('data/week5/runs/week5_completion_20261213')
def read(p):return [json.loads(x) for x in p.read_text(encoding='utf8').splitlines() if x.strip()]
clauses=read(P/'gazette_clause_comparison_v3.jsonl');current=read(B/'candidate_facts.jsonl')
group=collections.defaultdict(list)
for x in current:
 if x.get('source_id')!='1' or x.get('relation')!='hình thành từ':continue
 m=re.match(r'^(?:S1-)?(16\d\d)-(?:1-)?(\d{3})(?:-|$)',x['fact_id'],re.I)
 if m:group[(m.group(1),int(m.group(2)))].append(x)
def clean(s):return norm(re.sub(r'\s*\(trước sắp xếp;.*$','',s,flags=re.I)).casefold()
rows=[];tot=collections.Counter();by=collections.defaultdict(collections.Counter)
for r in clauses:
 if r['status']=='EXTRA_OFFICIAL_CLAUSE':continue
 n=r['resolution'];k=r['clause'];prior=group[(n,k)];oldnames={clean(x['object']) for x in prior}
 preds=parse(r['official_clause_text'] or '') or []
 for x in preds:x['matched_name_in_clause']=clean(x['object']) in oldnames
 missing=[x for x in preds if not x['matched_name_in_clause']]
 status='CONFLICT_QUARANTINE' if r['status']=='KNOWN_SOURCE_CONFLICT' else 'UNPARSED' if not preds else 'POTENTIAL_MISSING_REVIEW' if missing else 'NAME_MATCH_REVIEW'
 row={'resolution':n,'clause':k,'gazette_status':r['status'],'legal_file':r['official_gazette_file'],'existing_fact_ids':[x['fact_id'] for x in prior],'proposals':preds,'potential_missing_name':missing,'status':status,'limitations':'Object name match is not evidence of identity/dedup; scope may be incomplete. Official Gazette vs signed PDF and legal version still need review.'}
 rows.append(row);tot[status]+=1;tot['predicted_relations']+=len(preds);tot['potential_missing_names']+=len(missing);by[n][status]+=1;by[n]['potential_missing_names']+=len(missing)
with (P/'experimental_parser_queue.jsonl').open('x',encoding='utf8',newline='\n') as f:
 for x in rows:f.write(json.dumps(x,ensure_ascii=False)+'\n')
summary={'clauses':len(rows),'resolutions':len(by),'totals':dict(tot),'by_resolution':{k:dict(v) for k,v in sorted(by.items())},'warning':'Review queue only; no automated candidate promotion, identity match, source or semantic dedup.'}
(P/'experimental_parser_queue_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps({k:summary[k] for k in ('clauses','resolutions','totals')},ensure_ascii=False))
