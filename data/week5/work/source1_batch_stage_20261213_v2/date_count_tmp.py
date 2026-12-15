import re,json,collections
p='data/week5/work/source1_batch_stage_20261213_v2/working_candidate_facts.jsonl';c=collections.Counter();bad=[]
for r in (json.loads(x) for x in open(p,encoding='utf8')):
 if str(r.get('source_id'))!='1':continue
 m=re.match(r'^(?:S1-)?(16\d\d)-(?:1-)?(\d{3})(?:-|$)',r['fact_id'],re.I)
 c['source1']+=1
 if not m:c['unmatched']+=1;continue
 c['linked']+=1
 if (m[1],int(m[2])) in [('1679',3),('1679',7)]:c['source_conflict']+=1;continue
 c['not_quarantined']+=1
 if not r.get('effective_date'):c['missing_date']+=1
 else:c['existing_date_'+r['effective_date']]+=1
print(c)