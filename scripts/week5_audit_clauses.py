"""Audit clause numbering; output failures without claiming legal completeness."""
import csv,json
from collections import defaultdict,Counter
from pathlib import Path
p=Path('data/week5'); rows=list(csv.DictReader((p/'work/source1_clauses.csv').open(encoding='utf-8-sig')))
manifest=json.loads((p/'source1/manifest.json').read_text(encoding='utf8')); groups=defaultdict(list)
for row in rows: groups[row['resolution']].append(int(row['clause']))
audit=[]
for item in manifest:
 n=item['resolution']; a=groups[n]; c=Counter(a); missing=[i for i in range(1,max(a,default=0)+1) if i not in c]; dup=[i for i,num in c.items() if num>1]
 audit.append({'resolution':n,'count':len(a),'min':min(a,default=None),'max':max(a,default=None),'missing':missing,'duplicate':dup,'numbering_ok':bool(a) and not missing and not dup})
(p/'work/source1_audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf8')
print('continuous:',sum(x['numbering_ok'] for x in audit),'/',len(audit))
for x in audit:
 if not x['numbering_ok']: print(x)
