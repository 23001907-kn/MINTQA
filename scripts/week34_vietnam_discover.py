import requests,json,time,random,csv
from pathlib import Path
p=Path('data/week34_vietnam');p.mkdir(parents=True,exist_ok=True)
h={'User-Agent':'MINTQA-VI/0.1 (https://github.com/23001907-kn)','Accept':'application/sparql-results+json'}
queries={
'people':'?item wdt:P31 wd:Q5; wdt:P27 wd:Q881.',
'places':'?item wdt:P17 wd:Q881; wdt:P31 ?kind. VALUES ?kind { wd:Q515 wd:Q486972 wd:Q6256 wd:Q35657 wd:Q618123 wd:Q8502 wd:Q82794 wd:Q55488 wd:Q532 }',
'organizations':'?item wdt:P17 wd:Q881; wdt:P31 ?kind. VALUES ?kind { wd:Q43229 wd:Q4830453 wd:Q3918 wd:Q875538 wd:Q783794 wd:Q163740 wd:Q2385804 wd:Q1248784 }',
'works':'?item wdt:P495 wd:Q881; wdt:P31 ?kind. VALUES ?kind { wd:Q7725634 wd:Q11424 wd:Q571 wd:Q13442814 wd:Q482994 wd:Q7366 wd:Q47461344 wd:Q386724 }',
'events':'?item wdt:P17 wd:Q881; wdt:P31 ?kind. VALUES ?kind { wd:Q1656682 wd:Q178561 wd:Q198 wd:Q40231 wd:Q1190554 wd:Q188055 wd:Q15275719 wd:Q21514353 }'}
for domain,where in queries.items():
 q='SELECT DISTINCT ?item ?article WHERE { '+where+' ?article schema:about ?item; schema:isPartOf <https://vi.wikipedia.org/>. } LIMIT 600'
 path=p/(domain+'.json')
 try:
  r=requests.get('https://query.wikidata.org/sparql',params={'query':q,'format':'json'},headers=h,timeout=100);r.raise_for_status();obj=r.json()
 except Exception as e:obj={'error':str(e)}
 path.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
 print(domain,len(obj.get('results',{}).get('bindings',[])),obj.get('error',''),flush=True)
