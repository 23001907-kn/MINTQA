"""Experimental 11C prose and alias matching; no claim of validated KG semantics."""
import re, unicodedata, collections
import ahocorasick, mwparserfromhell
from mwparserfromhell.nodes import Heading, Tag, Template, Comment, ExternalLink, Wikilink
TONES=set('\u0300\u0301\u0303\u0309\u0323')
WORD=re.compile(r'[\w\u0300-\u036f]+', re.UNICODE)
BAD_SECTIONS={'chú thích','ghi chú','tham khảo','tài liệu tham khảo','nguồn tham khảo','liên kết ngoài','đọc thêm','sách tham khảo','thư mục'}
URL=re.compile(r'https?://[^\s<>]+',re.I)
def normal(s):
 s=unicodedata.normalize('NFD',s.casefold())
 return WORD.sub(lambda m: ''.join(c for c in m.group() if c not in TONES)+''.join(c for c in m.group() if c in TONES),s)
def isword(c):return c.isalnum() or c=='_' or unicodedata.category(c).startswith('M')
def clean(raw):
 code=mwparserfromhell.parse(raw);out=[];excluded=0; skip_level=None
 for section in code.get_sections(include_lead=True,include_headings=True,flat=True):
  hs=section.filter_headings(recursive=False);h=hs[0] if hs else None
  if h:
   if skip_level is not None and h.level<=skip_level:skip_level=None
   if skip_level is None and str(h.title).strip().casefold() in BAD_SECTIONS:skip_level=h.level
  if skip_level is not None:excluded+=1;continue
  for node in list(section.nodes):
   if isinstance(node,(Heading,Template,Comment,ExternalLink)):
    section.remove(node);continue
   if isinstance(node,Tag):
    name=str(node.tag).strip().casefold()
    if name in {'ref','references','gallery','math','table','script','style','source','syntaxhighlight','timeline'}:section.remove(node);continue
   if isinstance(node,Wikilink) and str(node.title).strip().casefold().startswith(('category:','thể loại:','file:','tập tin:','image:','hình:')):section.remove(node)
  # recurse refs/templates inside formatting; strip_code removes remaining markup while retaining ordinary text
  for tag in list(section.filter_tags(recursive=True)):
   if str(tag.tag).strip().casefold() in {'ref','references','gallery','math','table','script','style','source','syntaxhighlight','timeline'}:
    try:section.remove(tag,recursive=True)
    except ValueError:pass
  for template in list(section.filter_templates(recursive=True)):
   try:section.remove(template,recursive=True)
   except ValueError:pass
  out.append(URL.sub('',section.strip_code(normalize=True,collapse=True)))
 return '\n'.join(out),excluded
def make_index(metadata):
 aliases=collections.defaultdict(set)
 for q,m in metadata.items():
  for n in [m.get('label_vi'),m.get('viwiki_sitelink')]+m.get('aliases_vi',[]):
   key=normal((n or '').strip())
   if len(key)>=3:aliases[key].add(q)
 a=ahocorasick.Automaton()
 for key,qs in aliases.items():a.add_word(key,(key,qs))
 a.make_automaton();return a,aliases
def spans(sentence,automaton):
 s=normal(sentence);out=collections.defaultdict(list)
 for end,(key,qs) in automaton.iter(s):
  st=end-len(key)+1
  if st>0 and isword(s[st-1]):continue
  if end+1<len(s) and isword(s[end+1]):continue
  if len(qs)==1:out[next(iter(qs))].append((st,end+1,key))
 return out
def matched_pairs(hit,pairmap):
 result=set()
 for q,ss in hit.items():
  for o,i in pairmap.get(q,[]):
   if o not in hit:continue
   if any(a[1]<=b[0] or b[1]<=a[0] for a in ss for b in hit[o]):result.add(i)
 return result
def reference_pairs(hit,rows):
 result=set()
 for i,row in enumerate(rows):
  s=hit.get(row['subject_qid'],[]);o=hit.get(row['object_qid'],[])
  if any(a[1]<=b[0] or b[1]<=a[0] for a in s for b in o):result.add(i)
 return result
