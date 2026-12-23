import json,pathlib
p=pathlib.Path('data/week5/work/final_execution_20261217/summary.json');d=json.loads(p.read_text(encoding='utf-16'));print('complete',d['resolutions_complete'],'source4',d['source4_endpoint_review'],'source5',d['source5_endpoint_review'],'nq1655',d['source1_1655_scoped'],'bot',d['popularity']['bot']);print('source5 rows', [r for r in d['rows'] if r['source']=='5'])

