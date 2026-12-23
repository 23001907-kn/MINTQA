import json, collections, hashlib, statistics
from pathlib import Path
from scipy.stats import spearmanr
r=Path('data/week5'); d=r/'delivery_current'; w=r/'work/sprint07_20261218'
def read(p): return [json.loads(s) for s in p.read_text(encoding='utf8').splitlines() if s.strip()]
def dump(p,x): p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def lines(p,x): p.write_text(''.join(json.dumps(t,ensure_ascii=False)+'\n' for t in x),encoding='utf8')
p=read(d/'popularity_results.jsonl');f=read(d/'candidate_facts_20_fields.jsonl')
assert len(p)==1000 and len(f)==13489
reasons=collections.Counter()
for x in p:
 mr=x.get('missing_reasons') or {}
 if x.get('fact_pop_near_T1') is not None:
  x['fact_pop_near_T1_missing_reason']=None; mr.pop('fact_pop_near_T1',None)
 else:
  x['fact_pop_near_T1_missing_reason']='missing alias for subject or object';mr['fact_pop_near_T1']=x['fact_pop_near_T1_missing_reason']
 if x.get('F_R') is not None:
  x['F_R_missing_reason']=None;mr.pop('F_R',None)
 else:
  if x.get('fact_pop_near_T1') is None: reason='missing_alias'
  elif x.get('F_R_median') is not None and x['F_R_median']>0 and x['fact_pop_near_T1']==x['F_R_median']:reason='positive_median_tie_rule_unspecified'
  elif x.get('F_R_group') is None and not x.get('subject_type'):reason='missing_subject_type_for_fallback_group'
  else:reason='other_unresolved_group_or_value'
  x['F_R_missing_reason']=reason;mr['F_R']=reason;reasons[reason]+=1
 x['missing_reasons']=mr
assert reasons=={'missing_alias':22,'positive_median_tie_rule_unspecified':145}
lines(d/'popularity_results.jsonl',p)
pairs=[(x['fact_pop_near_T1'],x['fact_pop_2026']) for x in p if x.get('fact_pop_near_T1') is not None and x.get('fact_pop_2026') is not None]
rho=float(spearmanr(*zip(*pairs)).statistic);assert len(pairs)==978 and abs(rho-0.9018679618304212)<1e-12
strict=[(x['fact_pop_near_T1'],x['fact_pop_2022_strict_sensitivity']) for x in p if x.get('fact_pop_near_T1') is not None and x.get('fact_pop_2022_strict_sensitivity') is not None]
counts=collections.Counter(x.get('F_R') for x in p)
dump(w/'popularity_reproduction.json',{'missing_F_R_reasons':dict(reasons),'other_explicit_causes':{'missing_fact_pop_without_missing_alias':0,'insufficient_group':0,'missing_subject_type':0},'spearman_2022_2026':rho,'paired_n':len(pairs),'legacy_strict_rho':float(spearmanr(*zip(*strict)).statistic),'legacy_strict_n':len(strict),'F_R':{str(k):v for k,v in counts.items()},'metadata_repaired':'Cleared stale missing reasons for populated values and labeled unresolved reasons individually; no numeric counts changed.'})
ents=read(r/'work/sprint05_20261218/source1_new_subject_entities.jsonl'); byid={x['fact_id']:x for x in f}; mapping=[];matches=collections.defaultdict(list)
for e in ents:
 for fid in e['candidate_ids']:
  if fid not in byid:continue
  x=byid[fid]; mapping.append({'fact_id':fid,'subject_internal_id':e['internal_id'],'object_internal_id':None,'object_resolution':'UNRESOLVED','relation':x['relation'],'evidence_resolution':e['resolution'],'identity_status':'PROVISIONAL_LEGAL_CLAUSE_SUBJECT','source_url':e['source_url']})
  matches[(e['internal_id'],x['relation'],x['object'].strip().casefold())].append(fid)
for ev in read(r/'work/sprint06_20261218/nq1669_special_evidence.jsonl'):
 e=next(a for a in ents if a['resolution']=='1669' and a['clause']==ev['clause']);x=byid[ev['candidate_id']]
 mapping.append({'fact_id':x['fact_id'],'subject_internal_id':e['internal_id'],'object_internal_id':None,'object_resolution':'UNRESOLVED','relation':x['relation'],'evidence_resolution':'1669','identity_status':'PROVISIONAL_LEGAL_CLAUSE_SUBJECT','source_url':e['source_url']})
lines(w/'subject_fact_mapping.jsonl',mapping)
groups=[{'subject_internal_id':k[0],'relation':k[1],'object_literal_casefold':k[2],'fact_ids':v,'decision':'REVIEW_ONLY_NO_MERGE'} for k,v in matches.items() if len(v)>1]
lines(w/'possible_duplicates_review.jsonl',groups)
source_counts=[]
for src in map(str,range(1,8)):
 for label in ('New','Updated','KG-new'):
  rows=[x for x in f if src in str(x['source_id']).split('|') and x['label']==label]
  if rows:source_counts.append({'source':src,'label':label,'current_candidates':len(rows),'date_field_present_unverified':sum(bool(x.get('effective_date')) for x in rows),'both_qid_syntax_only':sum(bool(x.get('subject_qid') and x.get('object_qid')) for x in rows),'universe_complete':False,'semantic_unique':None,'verified_both_qid':None,'verified_dates':None,'event_count':None})
dump(w/'source_candidate_counts.json',source_counts)
dump(w/'mapping_coverage.json',{'provisional_subject_entities':len(ents),'candidate_subject_links':len(mapping),'distinct_candidate_subject_links':len({x['fact_id'] for x in mapping}),'candidate_count':len(f),'possible_duplicate_groups_review_only':len(groups),'note':'Clause-specific new subjects only; object identity and cross-source semantic dedup remain unresolved. No QID assertion or merge.'})
print(json.dumps({'missing_F_R':dict(reasons),'rho':rho,'n':len(pairs),'mapping':len(mapping),'entities':len(ents),'duplicate_review_groups':len(groups)},ensure_ascii=False))
