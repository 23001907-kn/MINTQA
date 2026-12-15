import json,re
p='data/week5/work/source1_batch_stage_20261213_v2/gazette_clause_comparison_v3.jsonl'
for x in map(json.loads,open(p,encoding='utf8')):
 if x['resolution'] in ('1667','1669') and x['status']!='EXTRA_OFFICIAL_CLAUSE' and not re.search(r'thành\s+(?:xã|phường|đặc khu)\s+mới\s+có\s+tên\s+gọi',x.get('official_clause_text') or '',re.I):print(x['resolution'],x['clause'],' '.join(x['official_clause_text'].split()))