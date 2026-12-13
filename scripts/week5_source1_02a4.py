"""Prompt 02A.4 conservative queue inventory and reproducible parser proposal run.

Writes only to a new isolated run; never treats transcript proposals as verified.
"""
import argparse,csv,hashlib,json,random,re,sys
from collections import Counter,defaultdict
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.week5_source1_02a import extract_collective_whole,extract_strict_partial,extract_whole_and_remainder,extract_explicit_whole_list,normalized
from src.week5_pipeline import adapt,REQUIRED
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'data/week5'
OLD=BASE/'runs/prompt02a_20261208'
PRIOR=BASE/'runs/prompt02a1_20261208'
SEED=20261208

def readjsonl(p):
 with p.open(encoding='utf8') as f:return [json.loads(line) for line in f if line.strip()]
def readcsv(p):
 with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def key(r):return (str(r['resolution']),int(r['clause']))
def analyze(quote,subject):
 if not subject:return None,[], 'unresolved_new_unit'
 for name,fn in [('collective_whole',extract_collective_whole),('whole_remainder',extract_whole_and_remainder),('explicit_whole_list',extract_explicit_whole_list),('strict_partial',extract_strict_partial)]:
  pieces=fn(quote)
  if pieces:
   if len({normalized(x[0]).casefold() for x in pieces})!=len(pieces):return None,[],'duplicate_unit_in_parser_output'
   return name,[(x[0],x[1]) for x in pieces],None
 return None,[],'unsupported_or_ambiguous_structure'
def risk(q):
 s=normalized(q).casefold();return {'partial':'một phần' in s,'remainder':'phần còn lại' in s or 'dân số còn lại' in s,'cross_clause':bool(re.search(r'khoản\s+\d+',s)), 'multi_adjustment':(s.count('một phần')+s.count('phần còn lại')>1),'rename':s.startswith('đổi tên'), 'text_artifact':bool(re.search(r'(?:\wthành\s+(?:xã|phường)|điều nàythành|\)và)',s))}
def build(base=BASE):
 old=base/'runs/prompt02a_20261208'; prior=base/'runs/prompt02a1_20261208'
 reviews=readjsonl(old/'clause_review.jsonl'); batch=readjsonl(prior/'batch50_review.jsonl');clauses=readcsv(base/'work/source1_clauses.csv');cmap={key(c):c for c in clauses}
 assert len(cmap)==len(clauses) and len(reviews)==581 and len({key(r) for r in reviews})==581
 extracted=[r for r in reviews if r['status']=='extracted_provisional'];waiting=[r for r in reviews if r['status']=='needs_review']; selected={(r['resolution_number'],int(r['clause'])) for r in batch}
 assert len(extracted)==7 and len(waiting)==574 and len(selected)==50 and selected<={key(r) for r in waiting}
 pending=[r for r in waiting if key(r) not in selected];assert len(pending)==524 and len({key(r) for r in pending})==524
 texts={n:normalized((base/'source1'/f'{n}.txt').read_text(encoding='utf8')) for n in {r['resolution'] for r in pending}}
 queue=[];proposals=[]
 for i,r in enumerate(sorted(pending,key=lambda x:(int(x['resolution']),int(x['clause'])))):
  c=cmap[key(r)];q=r['quote'];pat,units,reason=analyze(q,c['subject_candidate']); cid=f"{r['resolution']}-1-{int(r['clause']):03d}"; found=normalized(q) in texts[r['resolution']];
  item={'clause_id':cid,'resolution_number':r['resolution'],'article':1,'clause':int(r['clause']),'province':c['province'],'subject_candidate':c['subject_candidate'],'extracted_text':q,'transcript_url':r['doc_url'],'pdf_path':str((old/'signed_resolutions'/f"{r['resolution']}.pdf").relative_to(ROOT)),'pdf_pages':[],'page_location_status':'not_located','source_verification_status':'source_unverified','transcript_match_normalized':found,'risks':risk(q),'parser_status':'automated_candidate' if units else 'review_required','parser_pattern':pat,'parser_reason':reason,'candidate_fact_ids':[]}
  if not found:
   item.update(parser_status='review_required',parser_pattern=None,parser_reason='transcript_not_found');units=[]
  for j,(obj,scope) in enumerate(units,1):
   fid=f"{cid}-auto02a4-{j:02d}";raw={'fact_id':fid,'source_id':'1','domain':'hành chính','relation':'hình thành từ','label':'New_candidate','subject':c['subject_candidate']+' ('+c['province']+', mới 2025)','subject_qid':'','object':obj+' (trước sắp xếp; cần định danh)','object_qid':'','effective_date':'','passed_date':'','doc_url':r['doc_url'],'quote':q,'check_result':'not_checked','label_source':'official_doc'}
   f=adapt(raw,'source1_origin',i+2,'queue524.jsonl');f.provenance[0].update({'resolution':r['resolution'],'source_article':1,'source_clause':int(r['clause']),'source_verification_status':'source_unverified','extraction_status':'automated_candidate','parser_pattern':pat,'contribution_scope':scope,'pdf_path':item['pdf_path'],'pdf_pages':[]});f.review_reasons.extend(['automated_proposal_only_pdf_not_reviewed','identity_qid_date_T1_T2_unverified']);proposals.append(f.model_dump(mode='json'));item['candidate_fact_ids'].append(fid)
  queue.append(item)
 return queue,proposals

def choose(queue,seed=SEED):
 rng=random.Random(seed);groups=defaultdict(list)
 for r in queue:groups[r['resolution_number']].append(r)
 # Favor early text locations to make image review practicable; seeded ties and
 # deterministic ordering preserve exact reproducibility, no page is inferred.
 for v in groups.values():
  rng.shuffle(v);v.sort(key=lambda x:x['clause'])
 ranked=sorted(groups,key=lambda n:(-len(groups[n]),int(n))); chosen=[]; used=set()
 def add(x,why):
  if x['clause_id'] in used:return False
  chosen.append({**x,'selection_reason':why});used.add(x['clause_id']);return True
 # Both parser outcomes if available, followed by two per resolution.
 for wanted in ('automated_candidate','review_required'):
  a=[x for x in queue if x['parser_status']==wanted]
  if a:add(sorted(a,key=lambda x:(x['clause'],x['resolution_number']))[0],'parser_outcome')
 for n in ranked:
  for x in groups[n]:
   if sum(y['resolution_number']==n for y in chosen)>=2:break
   add(x,'province_coverage')
  if len(chosen)>=54:break
 for n in ranked:
  for x in groups[n]:
   if len(chosen)>=60:break
   add(x,'larger_queue_priority')
  if len(chosen)>=60:break
 assert len(chosen)==60 and len(used)==60 and len({x['province'] for x in chosen})>=15
 return chosen

def write(path,rows):
 with path.open('x',encoding='utf8',newline='\n') as f:
  for r in rows:f.write(json.dumps(r,ensure_ascii=False)+'\n')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--run-id',required=True);arg=ap.parse_args()
 if not re.fullmatch('[A-Za-z0-9_-]+',arg.run_id):raise ValueError('invalid run ID')
 queue,facts=build();sample=choose(queue);dest=BASE/'runs'/arg.run_id
 priorruns=[BASE/'runs'/x for x in ('prompt01_20261208_final','prompt02a_20261208','prompt02a1_20261208','prompt02a2_20261208','prompt02a3_20261208')]
 inputs=sorted({p for d in priorruns for p in d.rglob('*') if p.is_file()}|{BASE/'work/source1_clauses.csv',BASE/'work/source1_origin_unresolved.csv'}|set((BASE/'source1').glob('*.txt'))|set(ROOT.glob('*.pdf')))
 hashes={str(p.relative_to(ROOT)):digest(p) for p in inputs}
 dest.mkdir(exist_ok=False);write(dest/'queue524.jsonl',queue);write(dest/'automated_candidates.jsonl',facts);write(dest/'batch60.jsonl',sample)
 info={'seed':SEED,'input_sha256':hashes,'queue_count':len(queue),'prior_581':581,'prior_7':7,'prior_batch50':50,'sample_count':len(sample),'sample_provinces':len({x['province'] for x in sample}),'sample_strategy':'parser outcomes, then up to two low-clause IDs per province ranked by queue size; seeded tie order; fill from largest queues; no page inferred','queue_by_province':dict(Counter(x['province'] for x in queue)),'parser_counts':dict(Counter(x['parser_status'] for x in queue)),'parser_patterns':dict(Counter(x['parser_pattern'] or x['parser_reason'] for x in queue)),'automated_fact_proposals':len(facts),'transcript_not_matched':sum(not x['transcript_match_normalized'] for x in queue),'page_located':0,'sample_verified_source':0,'limitations':'Automated candidates have not been verified against the signed PDF; no semantic dedup or T1/T2 approval.'}
 with (dest/'manifest_02a4.json').open('x',encoding='utf8') as f:json.dump(info,f,ensure_ascii=False,indent=2)
 assert all(digest(ROOT/n)==h for n,h in hashes.items())
 print(json.dumps({k:v for k,v in info.items() if k!='input_sha256'},ensure_ascii=False));print('input_hashes',len(hashes))
if __name__=='__main__':main()
