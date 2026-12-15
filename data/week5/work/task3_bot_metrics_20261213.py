import json,collections,importlib.util,pathlib
from scipy.stats import spearmanr
p=pathlib.Path('data/week5/work/task3_bot_batch_20261213')
rows=[json.loads(x) for x in (p/'popularity_results.jsonl').open(encoding='utf8')]
spec=importlib.util.spec_from_file_location('summary',pathlib.Path('data/week5/delivery_current/summary.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
groups={}
for r in rows:
 groups.setdefault(r['subject_type'],{})[r['subject_qid']]=r['bot_stub']
bytype={}
for typ,subject in groups.items():
 c=collections.Counter(subject.values());n=len(subject);unknown=c['unknown'];v=c['true']
 bytype[typ]={'n':n,'true':v,'false':c['false'],'unknown':unknown,'true_lower_bound':v/n,'true_upper_bound':(v+unknown)/n,'unknown_rate':unknown/n}
m1=m.matrix(rows);m2=m.matrix([r for r in rows if r['bot_stub']!='true'])
delta={}
for a in m.KEYS:
 delta[a]={}
 for b in m.KEYS:
  before,after=m1[a][b],m2[a][b]
  delta[a][b]={'rho_before':before['rho'],'rho_after':after['rho'],'n_before':before['n'],'n_after':after['n'],'delta':None if before['rho'] is None or after['rho'] is None else after['rho']-before['rho']}
out={'facts':len(rows),'unique_subjects':len({r['subject_qid'] for r in rows}),'main_sample_count':sum(r.get('vi_views_12_months') is True for r in rows),'coverage':{k:sum(r.get(k) is not None for r in rows) for k in m.KEYS+['fact_pop_2026','F_R']},'by_type':bytype,'matrix':delta,'caveat':'Unknown bot statuses retained after exclusion; all counts per fact except bot subjects by type.'}
(p/'metrics.json').write_text(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
print('main sample',out['main_sample_count'],'coverage',out['coverage'])
print('types',bytype)
print('finite matrix cells',sum(v['rho_before'] is not None for sub in delta.values() for v in sub.values()))
