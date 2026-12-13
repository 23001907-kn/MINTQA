"""Classify all non-identical Gazette transcription pairs; classifications are review signals."""
import json,re,unicodedata,difflib,collections,pathlib
P=pathlib.Path('data/week5/work/source1_batch_stage_20261213_v2')
rows=[json.loads(s) for s in (P/'gazette_clause_comparison_v3.jsonl').read_text(encoding='utf8').splitlines()]
def tok(s):return re.findall(r'[^\W_]+',unicodedata.normalize('NFC',s).casefold(),flags=re.UNICODE)
def accent(s):
 for x,y in [('hoà','hòa'),('hoá','hóa'),('hoả','hỏa'),('hoã','hõa'),('hoạ','họa'),('thuỷ','thủy'),('thuỳ','thùy'),('thuý','thúy'),('thuỵ','thụy')]:s=s.replace(x,y)
 return s
out=[];tot=collections.Counter()
for x in rows:
 if x['status']!='TEXT_SIMILAR_REVIEW':continue
 a,b=tok(x['stored_clause_text']),tok(x['official_clause_text']);diff=[];cats=set()
 for tag,i,j,k,n in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
  if tag=='equal':continue
  before=' '.join(a[i:j]);after=' '.join(b[k:n])
  if ''.join(a[i:j])==''.join(b[k:n]):kind='WHITESPACE_JOIN_SPLIT'
  elif accent(before)==accent(after):kind='ACCENT_PLACEMENT'
  elif any(w in (a[i:j]+b[k:n]) for w in ('một','phần','lại','toàn','bộ','diện','tích','dân','số')):kind='SCOPE_OR_POPULATION_REVIEW'
  elif any(w in (a[i:j]+b[k:n]) for w in ('xã','phường','trấn','huyện','tỉnh','thành')):kind='UNIT_OR_NAME_REVIEW'
  else:kind='OTHER_WORDING_REVIEW'
  cats.add(kind);diff.append({'operation':tag,'stored':before,'official':after,'category':kind})
 label='FORMAT_ONLY_AUTO' if cats<=set(['WHITESPACE_JOIN_SPLIT','ACCENT_PLACEMENT']) else 'SUBSTANTIVE_OR_AMBIGUOUS_REVIEW'
 tot[label]+=1
 for c in cats:tot[c]+=1
 out.append({'resolution':x['resolution'],'clause':x['clause'],'official_gazette_file':x['official_gazette_file'],'official_gazette_pdf_sha256':x['official_gazette_pdf_sha256'],'classification':label,'differences':diff,'stored_clause_text':x['stored_clause_text'],'official_clause_text':x['official_clause_text'],'needs_human_review':label!='FORMAT_ONLY_AUTO','caveat':'Automatic token comparison; format classification does not establish fact identity or relation completeness.'})
assert len(out)==270
(P/'gazette_270_difference_triage.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in out),encoding='utf8')
print(json.dumps(dict(tot),ensure_ascii=False))
for x in out:
 if x['classification']!='FORMAT_ONLY_AUTO':print(x['resolution'],x['clause'],json.dumps(x['differences'],ensure_ascii=False))