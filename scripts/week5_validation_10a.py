import json, pathlib, hashlib, random, collections, datetime, argparse
from src.week5_pipeline import REQUIRED, Fact
parser=argparse.ArgumentParser()
parser.add_argument('--output',default='data/week5/runs/prompt10a_20261209')
args=parser.parse_args()
R=pathlib.Path('data/week5/runs'); O=pathlib.Path(args.output); O.mkdir(exist_ok=False)
read=lambda p:[json.loads(s) for s in p.read_text(encoding='utf8').splitlines() if s.strip()]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x): (O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def savej(n,x): (O/n).write_text(''.join(json.dumps(z,ensure_ascii=False,sort_keys=True)+'\n' for z in x),encoding='utf8')
old=R/'prompt09b_20261209'; rows=read(old/'screening.jsonl'); oldsel=read(old/'selected_locked.jsonl'); oldresearch=read(R/'prompt09a_20261209/review_partial/classification.jsonl'); excluded={x['pageid'] for x in oldresearch if x.get('review')}; assert len(excluded)==5
assert len(rows)==800 and len({x['logid'] for x in rows})==800
def page_key(x):return ('pageid',x['pageid']) if x['pageid']>0 else ('temporary_logid',x['logid'])
first={}
for x in rows:first.setdefault(page_key(x),x)
groups=['event_candidate','construction_candidate','organization_candidate','award_candidate']; pools={g:[] for g in groups}
for x in first.values():
 if x['preliminary_group'] in pools and not (x['pageid']>0 and x['pageid'] in excluded) and not x['current_redirect']:pools[x['preliminary_group']].append(x)
for g in groups:pools[g].sort(key=lambda x:(0 if '2025' in x['title_at_log'] else 1,x['timestamp_utc'],x['logid']))
corrected=[]
while len(corrected)<15 and any(pools.values()):
 for g in groups:
  if pools[g] and len(corrected)<15:
   x=pools[g].pop(0);corrected.append({'selection_index':len(corrected)+1,**x,'group_key_kind':page_key(x)[0],'temporary_key_is_not_page_identity':x['pageid']==0})
savej('selected_corrected.jsonl',corrected)
oldids={x['logid'] for x in oldsel}; newids={x['logid'] for x in corrected}
comparison={'old':[{k:x[k] for k in ('logid','pageid','title_at_log')} for x in oldsel],'corrected':[{k:x[k] for k in ('logid','pageid','title_at_log')} for x in corrected],'retained':len(oldids&newids),'removed':len(oldids-newids),'added':len(newids-oldids),'zero_pageid_newly_selected':[{k:x[k] for k in ('logid','pageid','title_at_log')} for x in corrected if x['logid'] not in oldids and x['pageid']==0],'selection_bias_unresolved':oldids!=newids,'note':'Temporary zero-page keys preserve logs, not evidence of distinct pages. No new candidates researched.'}
save('selection_comparison.json',comparison)
inputs=[R/'prompt08a_20261209/final_v2/facts.jsonl',old/'facts.jsonl',old/'screening.jsonl',old/'selected_locked.jsonl',R/'prompt09a_20261209/review_partial/classification.jsonl',R/'prompt07f_20261209/combined_statistics.json',R/'prompt07b_20261209/universe_1_v2.jsonl']+[R/f'prompt07a_20261209/universe_{i}.jsonl' for i in range(2,6)]
allfacts=[]
for sid,p in [('6',inputs[0]),('7',inputs[1])]:
 facts=read(p); seen=set(); universe=[]
 for f in sorted(facts,key=lambda z:z['fact_id']):
  assert f['source_id']==sid and f['fact_id'] not in seen and set(f)==set(REQUIRED);seen.add(f['fact_id'])
  assert f['subject'] and f['relation'] and f['object'];universe.append({'fact_id':f['fact_id'],'source_id':sid,'fact':f,'provenance':[{'input':str(p),'doc_url':f['doc_url']}]})
 savej('universe_'+sid+'.jsonl',universe); allfacts+=universe
 sample=random.Random(20261204).sample(universe,min(30,len(universe)));sample.sort(key=lambda z:z['fact_id']);savej('sample_'+sid+'.jsonl',sample)
# Compare QID pairs with previously frozen universes; relation ambiguity stays unresolved.
possible=[]
for p in inputs[6:]:
 for e in read(p):
  f=e.get('fact',e)
  for x in allfacts:
   g=x['fact'];sq=f.get('subject_qid');oq=f.get('object_qid')
   if sq and oq and sq==g.get('subject_qid') and oq==g.get('object_qid'):possible.append({'new_fact_id':g['fact_id'],'prior_fact_id':f.get('fact_id',e.get('fact_id')),'prior_input':str(p),'relation':f.get('relation'),'status':'possible_requires_relation_review'})
save('cross_source_check.json',{'method':'exact subject/object QID pair against frozen 1–5 universes; literals and missing QIDs cannot be decided','possible_matches':possible,'complete_cross_source_dedup':False})
vpf='https://vpf.vn/tin-tuc/tin-vleague/vong-25-lpbank-v-league-1-2024-25-thep-xanh-nam-dinh-bao-ve-thanh-cong-chuc-vo-dich/'
f1='https://www.formula1.com/en/racing/2025/japan';result='https://www.formula1.com/en/results/2025/races/1256/japan/race-result'
questions=['Đội nào vô địch V.League 1 mùa giải 2024–25?','Cuộc đua chính của Giải đua Công thức 1 Nhật Bản 2025 diễn ra ngày nào?','Cuộc đua chính của Giải đua Công thức 1 Nhật Bản 2025 được tổ chức tại đường đua nào?']
verdicts=[]
for x,q in zip(allfacts,questions):
 f=x['fact']; sid=f['source_id']; subj=f['subject_qid']; isdate=f['object_qid'] is None
 c1={'status':'PASS','reason':'Nguồn VPF khẳng định nhà vô địch mùa 2024/25 ở vòng 25.' if sid=='6' else 'Lịch F1 ghi cuộc đua ngày 06/04; bảng kết quả ghi Suzuka Circuit, tách cuối tuần 04–06/04.','urls':[vpf] if sid=='6' else [f1,result]}
 c2={'status':'UNVERIFIED','reason':'Sự kiện trong năm 2025; chưa truy xuất revision tại T1, không suy statement vắng. Ngày hiệu lực chức vô địch còn cần làm rõ.' if sid=='6' else 'Cuộc đua diễn ra 2025; chưa truy xuất revision T1, lịch thi đấu có thể đã công bố trước T1. Mapping quan hệ ngày chính xác còn cần đối chiếu.' if isdate else 'Cuộc đua diễn ra 2025; chưa truy xuất revision T1, địa điểm có thể đã dự kiến trước T1.','urls':[]}
 c3={'status':'N/A','reason':'Nhãn New','urls':[]}
 c4={'status':'PASS','reason':'Đã đối chiếu Wikidata item của đúng mùa và đội.' if sid=='6' else 'Đã đối chiếu item sự kiện 2025; ngày là literal không cần QID.' if isdate else 'Đã đối chiếu item sự kiện 2025 và đường đua Suzuka.','urls':['https://www.wikidata.org/wiki/'+subj]+(['https://www.wikidata.org/wiki/'+f['object_qid']] if f['object_qid'] else [])}
 c5={'status':'PASS','reason':'Câu hỏi chỉ rõ mùa hoặc cuộc đua chính, đòi một đội, một ngày hoặc một đường đua.','urls':[vpf] if sid=='6' else [f1,result]}
 verdicts.append({'fact_id':f['fact_id'],'source_id':sid,'check_status':'checked','C1':c1,'C2':c2,'C3':c3,'C4':c4,'C5':c5,'question':q,'answer':f['object'],'verdict':'UNVERIFIED','wikidata_mapping': 'P1346 winner' if sid=='6' else 'P585 candidate; event vs race semantics unresolved' if isdate else 'P276 location candidate; scope mapping unresolved','t1_revision_id':None,'t1_revision_timestamp':None,'t1_status':'api_failure_not_absence','t1_evidence_urls':[f'https://www.wikidata.org/w/api.php?action=query&prop=revisions&titles={subj}&rvprop=ids%7Ctimestamp%7Ccontent&rvslots=main&rvstart=2024-12-31T16%3A59%3A59Z&rvlimit=1&format=json&formatversion=2',f'https://www.wikidata.org/wiki/Special:History/{subj}'],'t1_error':'Web tool Internal Error on API and history page'})
savej('verdicts.jsonl',verdicts)
combined=json.loads(inputs[5].read_text(encoding='utf8'))
for sid in '67':
 v=[z for z in verdicts if z['source_id']==sid]; n=len(v);p=sum(z['verdict']=='PASS' for z in v);f=sum(z['verdict']=='FAIL' for z in v);u=n-p-f;dec=p+f
 combined.append({'source_id':sid,'universe_unique':sum(x['source_id']==sid for x in allfacts),'n_sampled':n,'n_checked':n,'n_pass':p,'n_fail':f,'n_unverified':u,'n_decided':dec,'decision_coverage':dec/n if n else None,'pass_rate_decided':p/dec if dec else None,'wilson_95':None,'projected_yield':None,'small_sample_warning':'n=1–2; no generalization'})
save('combined_statistics.json',combined)
manifest={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'seed':20261204,'sampling':'Python random.Random(seed).sample; fresh RNG per source; sorted IDs','universe_sha256':{s:sha(O/f'universe_{s}.jsonl') for s in '67'},'sample_ids':{s:[x['fact_id'] for x in read(O/f'sample_{s}.jsonl')] for s in '67'},'input_sha256':{str(p):sha(p) for p in inputs},'source_1_5_stats_inherited_unchanged':True,'old_runs_modified':False,'pdf_page_4_reviewed':True,'cross_source_dedup':'partial, missing identities and semantic relation equivalence','notes':'No newly selected candidate researched; New history unverified; source 6 effective date provisional.'}
save('manifest.json',manifest)
print(json.dumps({'comparison':comparison,'manifest':manifest,'stats':combined},ensure_ascii=False,indent=2))
