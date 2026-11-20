"""Deterministic stratification; existing domain labels are provisional."""
from collections import Counter
import hashlib


def stratified(facts, target=40, max_subject=4, seed=42):
    if target < 0 or max_subject < 1:
        raise ValueError('invalid sampling limits')
    selected=[]
    for domain in ('literature','history','geography'):
        pool=[f for f in facts if f.domain==domain]
        pool.sort(key=lambda f: hashlib.sha256(f'{seed}:{f.fact_id}'.encode()).hexdigest())
        by_subject=Counter()
        for fact in pool:
            if sum(x.domain==domain for x in selected)>=target: break
            if by_subject[fact.subject_id]>=max_subject: continue
            selected.append(fact); by_subject[fact.subject_id]+=1
    return selected
