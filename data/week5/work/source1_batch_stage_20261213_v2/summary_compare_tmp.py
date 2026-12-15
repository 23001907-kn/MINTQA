import json,collections,re
p='data/week5/work/source1_batch_stage_20261213_v2/gazette_clause_comparison_v3.jsonl';a=[json.loads(s) for s in open(p,encoding='utf8')]
g=collections.defaultdict(list)
for x in a:g[x['resolution']].append(x)
for n,rr in sorted(g.items()):
 summary=[x for x in rr if x['status']=='EXTRA_OFFICIAL_CLAUSE'];assert len(summary)==1
 t=' '.join(summary[0]['official_clause_text'].split());m=re.search(r'có\s+(\d+)\s+đơn vị hành chính cấp xã',t,re.I);total=int(m[1]) if m else None
 rows=[x for x in rr if x['status']!='EXTRA_OFFICIAL_CLAUSE'];formed=sum(bool(re.search(r'thành\s+(?:xã|phường|đặc khu)\s+mới\s+có\s+tên\s+gọi',x.get('official_clause_text') or '',re.I)) for x in rows)
 if 'không thực hiện sắp xếp' not in t:print(n,'summary_total',total,'new_simple',formed,'diff',total-formed if total is not None else None,'clauses',len(rows))