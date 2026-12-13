import pathlib,json,collections,unicodedata,re,sys
sys.path.insert(0,str(pathlib.Path.cwd()))
from scripts.week5_source1_parser_experimental import parse,norm
R=pathlib.Path('data/week5/runs');P=pathlib.Path('data/week5/work/source1_batch_stage_20261213_v2')
inputs=[R/'prompt02a4b_20261208/reference_complete.jsonl',R/'prompt02a4c_20261208/reference_complete_added.jsonl',R/'prompt02a4c_20261208/additional_references.jsonl',R/'prompt02a4c_20261208/hanoi_references.jsonl']
refs=[json.loads(x) for p in inputs for x in p.read_text(encoding='utf8').splitlines()];assert len(refs)==58 and len({x['clause_id'] for x in refs})==58
def canonical(v):return norm(v).casefold()
def scope(v):
 v=canonical(v)
 if 'còn lại' in v:return 'remainder'
 if 'một phần' in v:return 'partial'
 if 'toàn bộ' in v:return 'whole'
 return 'unknown'
tp=fp=fn=scope_error=0;detail=[]
for r in refs:
 pred=parse(r.get('source_quote','')) or []; gold={canonical(x['object']):scope(x['scope']) for x in r['reference_units']};out={canonical(x['object']):x['scope'] for x in pred}
 shared=set(gold)&set(out);a=len(shared);b=len(set(out)-set(gold));c=len(set(gold)-set(out));bad=sum(gold[x]!='unknown' and out[x]!=gold[x] for x in shared)
 tp+=a;fp+=b;fn+=c;scope_error+=bad
 detail.append({'clause_id':r['clause_id'],'tp':a,'fp':b,'fn':c,'scope_error':bad,'gold_n':len(gold),'pred_n':len(out),'predicted':pred,'gold':r['reference_units']})
s={'dataset':'58 manually reviewed clauses','tp':tp,'fp':fp,'fn':fn,'scope_errors_on_matched':scope_error,'precision':tp/(tp+fp) if tp+fp else None,'recall':tp/(tp+fn) if tp+fn else None,'limitations':'Object name comparison only, scope simplified; not evidence of overall correctness or identity. No automatic promotion.'}
(P/'experimental_parser_evaluation.json').write_text(json.dumps({'summary':s,'detail':detail},ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps(s,ensure_ascii=False))
