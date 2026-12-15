import json,pathlib
p=pathlib.Path('data/week5/work/task2_closure_round2_20261213'); f=p/'sample_reviews_updated.jsonl'
rows=[json.loads(x) for x in f.read_text(encoding='utf8').splitlines()];groups=[json.loads(x) for x in (p/'revision_groups.jsonl').read_text(encoding='utf8').splitlines()]
by={fid:g for g in groups for fid in g['fact_ids']};n=0
for r in rows:
 if r['fact_id'] not in by:continue
 g=by[r['fact_id']]; c=r['conditions']['C2'];assert c['status']=='UNKNOWN'
 ev=c.get('evidence') or {};ev['batch_history_round2']={'qid_candidate':g['qid_candidate'],'qid_identity_verified':False,'revision_id':g['revision_id'],'timestamp':g['timestamp'],'url':g['url'],'P1365_statements':g['P1365'],'reason':'Chưa xác lập danh tính QID tái sử dụng và ánh xạ ngữ nghĩa; không suy C2 từ thiếu P1365.'};c['evidence']=ev
 for m in r.get('missing_evidence',[]):
  if m['condition']=='C2':m['evidence']=ev
 n+=1
f.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows),encoding='utf8')
print('updated evidence for',n,'visits')
