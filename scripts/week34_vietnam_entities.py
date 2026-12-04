import csv,json,requests,time
from pathlib import Path
p=Path('data/week34_vietnam'); raw=p/'popularity_raw';raw.mkdir(exist_ok=True)
rows=list(csv.DictReader((p/'sample_1000.csv').open(encoding='utf-8-sig')))
h={'User-Agent':'MINTQA-VI/0.1 (https://github.com/23001907-kn)'}
for i in range(0,len(rows),50):
 path=raw/f'entities_{i//50:02}.json'
 if path.exists():continue
 try:
  r=requests.get('https://www.wikidata.org/w/api.php',params={'action':'wbgetentities','ids':'|'.join(x['qid'] for x in rows[i:i+50]),'props':'sitelinks|labels|aliases|claims','languages':'vi','format':'json'},headers=h,timeout=50);r.raise_for_status();j=r.json()
 except Exception as e:j={'_error':str(e)}
 path.write_text(json.dumps(j,ensure_ascii=False),encoding='utf-8')
 print('entities',i+len(rows[i:i+50]),flush=True)
