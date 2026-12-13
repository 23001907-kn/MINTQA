import requests,pathlib,json,re,datetime
u='https://dumps.wikimedia.org/other/mediawiki_content_history/viwiki/2026-11-01/xml/bzip2/';r=requests.get(u,headers={'User-Agent':'MINTQA-VI-Research/1.0 (academic)'},timeout=30);html=r.text
rows=re.findall(r'href="([^"]+\.bz2)"[^\n]*?\s(\d+)\s*$',html,re.MULTILINE)
result={'url':u,'status':r.status_code,'rows':rows,'sum_bytes':sum(int(x[1]) for x in rows),'files':len(rows),'excerpt':html[:1500]};pathlib.Path('data/week5/runs/prompt11b_20261209/history_directory.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in result.items() if k!='rows'},ensure_ascii=False))
