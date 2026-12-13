import json,re
from pathlib import Path
from datetime import datetime, timezone
R=Path(__file__).resolve().parents[1]
D=R/'data/week5/runs/prompt07b_20261209'
SRC=R/'data/week5/source2/202_2025_QH15.txt'
def n(s):return re.sub(r'\s+',' ',s or '').strip().casefold()
s=n(SRC.read_text(encoding='utf-8'))
rows=[]
for line in (D/'sample_2.jsonl').read_text(encoding='utf-8').splitlines():
 sample=json.loads(line); fact=sample['fact']
 if fact['label']!='New': continue
 quote=fact.get('quote') or ''
 rows.append({'source_id':'2','fact_id':sample['fact_id'],'check_status':'in_progress','saved_quote_match_official_report_text':bool(quote) and n(quote) in s,'saved_text_path':str(SRC.relative_to(R)),'pdf_path':'data/week5/source2/202_2025_QH15.pdf','pdf_text_extraction':'scanned pages, no usable text extracted','C1':'UNVERIFIED','C2':'UNVERIFIED','C3':'N/A','C4':'UNVERIFIED','C5':'UNVERIFIED','verdict':None,'reason':'Quote search in saved government text only; PDF semantics, historical Wikidata, IDs and unique answer not yet independently verified.','checked_at':datetime.now(timezone.utc).isoformat()})
(D/'checks_in_progress.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows),encoding='utf-8')
print('source2 investigated:',len(rows),'quotes found:',sum(x['saved_quote_match_official_report_text'] for x in rows),'status: in_progress')
