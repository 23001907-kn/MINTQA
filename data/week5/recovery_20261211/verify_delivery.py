import collections,hashlib,json,pathlib,re
P=pathlib.Path(__file__).resolve().parent
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def rows(p):
 with p.open(encoding='utf8') as f:return [json.loads(x) for x in f if x.strip()]
def main():
 facts=rows(P/'candidate_facts.jsonl');pop=rows(P/'popularity_results.jsonl');changes=rows(P/'change_log.jsonl')
 ids=[x['fact_id'] for x in facts];assert len(ids)==len(set(ids));assert len(pop)==1000 and len({x['fact_id'] for x in pop})==1000
 assert set(ids)=={x['fact_id'] for x in rows(P.parent/'final_delivery/candidate_facts.jsonl')}
 assert sum(x['property_id'] in ('P17','P27','P495') for x in pop)<=200
 assert all(x['fact_pop_near_T1'] is None for x in pop)
 assert all(x['check_result']!='PASS' or all(v.get('verdict')=='PASS' for v in x['checks_by_source'].values()) for x in facts if x['in_sample'])
 print(json.dumps({'candidate_facts':len(facts),'source_attributions':sum(len(x['source_ids']) for x in facts),'labels':dict(collections.Counter(x['label'] for x in facts)),'verdicts':dict(collections.Counter(v['verdict'] for x in facts for v in x['checks_by_source'].values())),'qid_two_ends_syntax':sum(bool(re.fullmatch('Q[1-9][0-9]*',str(x.get('subject_qid') or '')) and re.fullmatch('Q[1-9][0-9]*',str(x.get('object_qid') or ''))) for x in facts),'effective_exact_day':sum(bool(re.fullmatch(r'\d{4}-\d{2}-\d{2}',str(x.get('effective_date') or ''))) for x in facts),'changes':len(changes),'popularity_sample':len(pop),'bot_fact_rows':dict(collections.Counter(x['bot_stub'] for x in pop)),'files':{p.name:sha(p) for p in [P/'candidate_facts.jsonl',P/'popularity_results.jsonl',P/'bao_cao_tuan5.pdf',P/'verify_delivery.py']}},ensure_ascii=False,indent=2))
if __name__=='__main__':main()