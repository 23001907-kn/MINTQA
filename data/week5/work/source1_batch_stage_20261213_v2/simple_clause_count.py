import json,re,collections
P='data/week5/work/source1_batch_stage_20261213_v2/'
qs=[json.loads(s) for s in open(P+'experimental_parser_queue.jsonl',encoding='utf8')]
g={(x['resolution'],x['clause']):x for x in (json.loads(s) for s in open(P+'gazette_clause_comparison_v3.jsonl',encoding='utf8')) if x['status']!='EXTRA_OFFICIAL_CLAUSE'}
pat=re.compile(r'^Sắp xếp toàn bộ diện tích tự nhiên, quy mô dân số của các (xã|phường) (.+?) thành (xã|phường) mới có tên gọi là (xã|phường) (.+?)\.?$',re.I)
a=[]
for q in qs:
 if q['status']!='POTENTIAL_MISSING_REVIEW' or q['existing_fact_ids']:continue
 text=' '.join(g[(q['resolution'],q['clause'])]['official_clause_text'].split());m=pat.fullmatch(text)
 if not m:continue
 if any(w in m[2].casefold() for w in ('một phần','còn lại','theo quy định','(')):continue
 if not all(z['scope']=='whole' and z['object'].casefold().startswith(m[1].casefold()+' ') for z in q['proposals']):continue
 a.append(q)
print('clauses',len(a),'names',sum(len(x['potential_missing_name']) for x in a))
for q in a[:5]:print(q['resolution'],q['clause'],' '.join(g[(q['resolution'],q['clause'])]['official_clause_text'].split()))