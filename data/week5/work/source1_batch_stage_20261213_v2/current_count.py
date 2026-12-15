import json,collections
p='data/week5/work/source1_batch_stage_20261213_v2/working_candidate_facts.jsonl';rows=[json.loads(s) for s in open(p,encoding='utf8')];print('total',len(rows))
for source in map(str,range(1,8)):
 a=[x for x in rows if source in (x.get('source_ids') or str(x.get('source_id','')).split('|'))];c=collections.Counter(x['label'] for x in a)
 print(source,len(a),dict(c),'date_present',sum(bool(x.get('effective_date')) for x in a),'quarantine',sum((x.get('source_correction') or {}).get('candidate_inclusion')=='EXCLUDE_PENDING_REVIEW' for x in a))