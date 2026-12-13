import json,re,collections,pathlib
from scripts.week5_source1_parser_experimental import parse,norm
base=pathlib.Path('data/week5/work/source1_batch_stage_20261213_v2')
rows=[json.loads(x) for x in pathlib.Path('data/week5/runs/week5_completion_20261213/candidate_facts.jsonl').read_text(encoding='utf8').splitlines() if 'origin-sourcecheck' in x]
refs={json.loads(x)['clause_id'] for p in ['data/week5/runs/prompt02a4b_20261208/reference_complete.jsonl','data/week5/runs/prompt02a4c_20261208/reference_complete_added.jsonl','data/week5/runs/prompt02a4c_20261208/additional_references.jsonl','data/week5/runs/prompt02a4c_20261208/hanoi_references.jsonl'] for x in pathlib.Path(p).read_text(encoding='utf8').splitlines()}
gaz={(str(x['resolution']),int(x['clause'])):x for x in (json.loads(s) for s in (base/'gazette_clause_comparison_v3.jsonl').read_text(encoding='utf8').splitlines())}
groups=collections.defaultdict(list)
for x in rows:
 m=re.match(r'S1-(\d+)-(\d+)-origin-sourcecheck-',x['fact_id'])
 if m and f'{m[1]}-1-{int(m[2]):03d}' not in refs:groups[(m[1],int(m[2]))].append(x)
def canon(v):return norm(v).casefold()
def scope(v):
 v=canon(v)
 if 'còn lại' in v:return 'remainder'
 if 'một phần' in v:return 'partial'
 if 'toàn bộ' in v:return 'whole'
 return 'unknown'
tot=collections.Counter();details=[]
for key,rs in sorted(groups.items()):
 g=gaz.get(key)
 if not g or g['status'] not in ('EXACT','TEXT_SIMILAR_REVIEW'):continue
 gold={canon(re.sub(r'\s*\(trước sắp xếp; cần định danh\)$','',r['object'])):scope(r['original_fact']['scope']) for r in rs}
 pred={canon(r['object']):r['scope'] for r in (parse(g['official_clause_text']) or [])}
 a=set(gold)&set(pred);tp=len(a);fp=len(set(pred)-set(gold));fn=len(set(gold)-set(pred));err=sum(gold[x]!='unknown' and gold[x]!=pred[x] for x in a)
 tot.update(tp=tp,fp=fp,fn=fn,scope_error=err);details.append({'resolution':key[0],'clause':key[1],'tp':tp,'fp':fp,'fn':fn,'scope_error':err,'extra_names':sorted(set(pred)-set(gold)),'missing_names':sorted(set(gold)-set(pred))})
tot['clauses']=len(details);tot['gold_rows']=sum(len(v) for v in groups.values());tot['precision']=tot['tp']/(tot['tp']+tot['fp']) if tot['tp']+tot['fp'] else None;tot['recall']=tot['tp']/(tot['tp']+tot['fn']) if tot['tp']+tot['fn'] else None
out={'summary':dict(tot),'limitations':'Previously extracted source-check set, independent of 58 development clauses; comparison is name and simplified scope, not legal identity or proof of completeness. No automatic promotion.','details':details}
(base/'experimental_parser_holdout.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(json.dumps(out['summary'],ensure_ascii=False))