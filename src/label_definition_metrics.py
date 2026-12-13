"""Reproducible Section 9 descriptive metrics; not a significance claim."""
from collections import Counter,defaultdict
import math
from scipy.stats import spearmanr

def question_accuracy(rows):
    groups=defaultdict(list)
    for r in rows:
        if r.get('hop_count')==1 and r.get('temporal_label') in ('Old','New') and r.get('model') and isinstance(r.get('correct'),bool):
            groups[(r['model'],r['temporal_label'])].append(r['correct'])
    return [{'model':k[0],'label':k[1],'n':len(v),'accuracy':sum(v)/len(v)} for k,v in sorted(groups.items())]

def popularity_accuracy(rows):
    groups=defaultdict(list)
    for r in rows:
        if r.get('hop_count')==1 and r.get('model') and r.get('popularity_quantile') is not None and isinstance(r.get('correct'),bool):
            groups[(r['model'],str(r['popularity_quantile']))].append(r['correct'])
    return [{'model':k[0],'quantile':k[1],'n':len(v),'accuracy':sum(v)/len(v)} for k,v in sorted(groups.items())]

def updated_old_answer_rate(rows):
    groups=defaultdict(list)
    for r in rows:
        if r.get('benchmark')=='VI-UPD' and r.get('mode')=='closed_book' and r.get('model') and isinstance(r.get('answered_old_value'),bool) and r.get('cutoff_relation') in ('before_effective','after_or_equal','unknown'):
            groups[(r['model'],r['cutoff_relation'])].append(r['answered_old_value'])
    return [{'model':k[0],'cutoff_relation':k[1],'n':len(v),'old_answer_rate':sum(v)/len(v)} for k,v in sorted(groups.items())]

def reliability(reviews):
    byq=defaultdict(list)
    for r in reviews:
        if r.get('question_id') and r.get('reviewer_id') and isinstance(r.get('is_error'),bool):
            byq[r['question_id']].append(r)
    pairs=[];invalid=[]
    for q,rs in byq.items():
        if len(rs)!=2 or rs[0]['reviewer_id']==rs[1]['reviewer_id']:
            invalid.append(q);continue
        pairs.append((rs[0]['is_error'],rs[1]['is_error']))
    if not pairs:return {'n_pairs':0,'kappa':None,'error_rate':None,'invalid_question_ids':invalid,'section_6_6_gate':'NOT_MEASURABLE'}
    n=len(pairs);observed=sum(a==b for a,b in pairs)/n
    pa=sum(a for a,b in pairs)/n;pb=sum(b for a,b in pairs)/n
    expected=pa*pb+(1-pa)*(1-pb);kappa=(observed-expected)/(1-expected) if expected<1 else None
    return {'n_pairs':n,'kappa':kappa,'error_rate':None,'error_rate_reason':'requires adjudication rule for disagreements','invalid_question_ids':invalid,'section_6_6_gate':'NOT_MEASURABLE','note':'300 stratified questions, independence, per-criterion reviews and adjudicated error rate still require separate checks'}

def pairwise_spearman(rows,keys):
    result={}
    for a in keys:
        result[a]={}
        for b in keys:
            pairs=[(r[a],r[b]) for r in rows if isinstance(r.get(a),(int,float)) and not isinstance(r.get(a),bool) and isinstance(r.get(b),(int,float)) and not isinstance(r.get(b),bool) and math.isfinite(r[a]) and math.isfinite(r[b])]
            rho=None
            if len(pairs)>=3 and len({x for x,y in pairs})>1 and len({y for x,y in pairs})>1:
                rho=float(spearmanr([x for x,y in pairs],[y for x,y in pairs]).statistic)
                if not math.isfinite(rho):rho=None
            result[a][b]={'n':len(pairs),'rho':rho}
    return result

def sensitivity(rows):
    out=[]
    for threshold in (20,30):
        for method in ('fact_pop','vi_views','global_pop'):
            for side in ('top','bottom'):
                picked=[r for r in rows if r.get('model') and r.get('all_facts_extreme',{}).get(method,{}).get(str(threshold))==side and isinstance(r.get('correct'),bool)]
                groups=defaultdict(list)
                for r in picked:groups[(r['model'],r.get('temporal_label','unknown'))].append(r['correct'])
                for (model,label),vals in sorted(groups.items()):out.append({'threshold_percent':threshold,'metric':method,'side':side,'model':model,'label':label,'n':len(vals),'accuracy':sum(vals)/len(vals)})
    return out