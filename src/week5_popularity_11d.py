"""11D experimental alias comparison. Legacy deliberately preserves overlapping/shared aliases."""
import collections
from src.week5_popularity_11c import normal, isword, make_index, clean

def extract_spans(sentence,automaton,policy):
 s=normal(sentence);hits=collections.defaultdict(list)
 for end,(key,qs) in automaton.iter(s):
  start=end-len(key)+1
  if start>0 and isword(s[start-1]):continue
  if end+1<len(s) and isword(s[end+1]):continue
  if policy=='strict' and len(qs)!=1:continue
  for q in qs:hits[q].append((start,end+1,key))
 return hits

def optimized(hits,pairs,policy):
 out=set()
 for subject,ss in hits.items():
  for obj,i in pairs.get(subject,[]):
   oo=hits.get(obj,())
   if not oo:continue
   if policy=='legacy' or any(a[1]<=b[0] or b[1]<=a[0] for a in ss for b in oo):out.add(i)
 return out

def reference(hits,rows,policy):
 out=set()
 for i,row in enumerate(rows):
  a=hits.get(row['subject_qid'],());b=hits.get(row['object_qid'],())
  if a and b and (policy=='legacy' or any(x[1]<=y[0] or y[1]<=x[0] for x in a for y in b)):out.add(i)
 return out

def extract_dual(sentence,automaton):
 """One normalization/Aho pass, returning legacy and strict span indexes."""
 s=normal(sentence);legacy=collections.defaultdict(list);strict=collections.defaultdict(list)
 for end,(key,qs) in automaton.iter(s):
  start=end-len(key)+1
  if start>0 and isword(s[start-1]):continue
  if end+1<len(s) and isword(s[end+1]):continue
  span=(start,end+1,key)
  for q in qs:legacy[q].append(span)
  if len(qs)==1:strict[next(iter(qs))].append(span)
 return legacy,strict
