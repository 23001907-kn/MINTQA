import collections,json,pathlib
P=pathlib.Path('data/week5/final_three_tasks_20261211');rows=[json.loads(x) for x in (P/'popularity_results.jsonl').open(encoding='utf8')];rels={}
for prop in sorted({r['property_id'] for r in rows}):
 rr=[x for x in rows if x['property_id']==prop];vals=[x['fact_pop_near_T1'] for x in rr if x['fact_pop_near_T1'] is not None];rels[prop]={'n_facts':len(rr),'fallback_if_lt30':'subject type' if len(rr)<30 else None,'historical_valid':len(vals),'median':None,'zero_fraction':None,'F_R_status':'UNRESOLVED','reason':'No full near-T1 corpus; median and zero rate not computed.'}
(P/'relation_popularity.json').write_text(json.dumps(rels,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print('relations',len(rels),'valid T1',sum(x['historical_valid'] for x in rels.values()))