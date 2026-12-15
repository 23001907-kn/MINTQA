import collections,json,pathlib
P=pathlib.Path('data/week5/final_three_tasks_20261211');f=P/'popularity_results.jsonl';rows=[json.loads(x) for x in f.open(encoding='utf8')];probes=json.loads((P/'bot_targeted_responses.json').read_text(encoding='utf8'));by={x['qid']:x for x in probes if x['bot_stub']=='false'}
for x in rows:
 z=by.get(x['subject_qid'])
 if z:
  x['bot_stub']='false';x['bot_stub_missing_reason']=None;x['missing_reasons'].pop('bot_stub',None);x['bot_stub_evidence']={'file':'bot_targeted_responses.json','revision_id':z['revision_id'],'timestamp':z['revision_timestamp'],'conservative_cleaned_length':z['conservative_cleaned_length'],'reason':z['reason']}
with f.open('w',encoding='utf8') as h:
 for x in rows:h.write(json.dumps(x,ensure_ascii=False,sort_keys=True)+'\n')
types={}
for typ in sorted({x['subject_type'] for x in rows}):
 ss={x['subject_qid']:x for x in rows if x['subject_type']==typ};c=collections.Counter(x['bot_stub'] for x in ss.values());types[typ]={'entities':len(ss),'true':c['true'],'false':c['false'],'unknown':c['unknown'],'rate_true_among_decided':0.0 if c['false'] else None}
(P/'bot_summary.json').write_text(json.dumps(types,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print('new_false_subjects',len(by),'new_false_fact_rows',sum(x['subject_qid'] in by for x in rows),'subjects',dict(collections.Counter(x['bot_stub'] for x in {r['subject_qid']:r for r in rows}.values())))