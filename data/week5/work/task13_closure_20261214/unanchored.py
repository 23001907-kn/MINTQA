exec(open('data/week5/work/task13_execution_20261214/dedup_probe.py',encoding='utf-8-sig').read().split('print(c);')[0])
for y in prev:
 if not re.search(r'16(?:5[4-9]|[6-7]\d|8[0-7])',y['fact_id']+' '+y['doc_url']):print('unanchored',y['fact_id'],y['doc_url'])
