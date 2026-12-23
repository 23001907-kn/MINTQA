import pathlib,json,sys,re
sys.path.insert(0,str(pathlib.Path.cwd()));from src.week5_popularity_11c import clean
for f,q in [('batch_004','Q1033935'),('batch_009','Q10369782'),('serial_076','Q10799490'),('serial_083','Q10799536')]:
 path=pathlib.Path('data/week5/work/task3_t1_bot_individual_20261213')/(f+'.json');d=json.loads(path.read_text(encoding='utf8'));s=next(x for x in d['subjects'] if x['qid']==q);page=next(x for x in d['response']['query']['pages'] if x['title']==s['title']);txt,_=clean(page['revisions'][0]['slots']['main']['content']); parts=[x.strip() for x in txt.splitlines() if len(x.strip())>=50];print(q,sum(map(len,parts)),len(parts),len(''.join(''.join(parts).split())))
