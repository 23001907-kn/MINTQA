"""Check formatting-only source clauses without dropping accents, names, or scope words."""
import json,unicodedata,re,pathlib
P=pathlib.Path('data/week5/work/source1_batch_stage_20261213_v2');p=P/'gazette_270_difference_triage.jsonl'
def normalize(s):
 s=unicodedata.normalize('NFC',s).casefold()
 for a,b in [('hoà','hòa'),('hoá','hóa'),('hoả','hỏa'),('hoã','hõa'),('hoạ','họa'),('thuỷ','thủy'),('thuỳ','thùy'),('thuý','thúy'),('thuỵ','thụy')]:s=s.replace(a,b)
 return ''.join(re.findall(r'[^\W_]+',s,flags=re.UNICODE))
a=[x for x in (json.loads(l) for l in p.read_text(encoding='utf8').splitlines()) if x['classification']=='FORMAT_ONLY_AUTO']
bad=[(x['resolution'],x['clause']) for x in a if normalize(x['stored_clause_text'])!=normalize(x['official_clause_text'])]
assert len(a)==268
print(json.dumps({'total':len(a),'equal_after_format_only':len(a)-len(bad),'unresolved':bad},ensure_ascii=False))