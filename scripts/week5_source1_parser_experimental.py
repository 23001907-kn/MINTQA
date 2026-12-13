"""Experimental source 1 parser; emits review proposals, never verified facts."""
import re,unicodedata
def norm(s):return ' '.join(unicodedata.normalize('NFC',s).split())
def parse(q):
 q=norm(q)
 q=re.sub(r'(?<!\w)vàcác(?=\s)', 'và các', q, flags=re.I)
 if not q.lower().startswith('sắp xếp '):return None
 end=re.search(r'\s+thành\s+(?:xã|phường)\s+mới\s+có\s+tên\s+gọi\s+là\s+(?:xã|phường)\s+[^.]+\.?$',q,re.I)
 if not end:return None
 head=q[:end.start()]
 pre=re.match(r'^Sắp xếp\s+(toàn bộ|một phần)\s+diện tích tự nhiên(?:,?\s*quy mô dân số)?\s+của\s+',head,re.I)
 if not pre:return None
 current_scope='partial' if pre.group(1).lower()=='một phần' else 'whole';current_basis='area_and_population' if 'quy mô dân số' in pre.group(0).lower() else 'area_only';body=head[pre.end():]
 marker=re.compile(r'(?:một phần\s+diện tích tự nhiên(?:,?\s*quy mô dân số)?\s+của|phần còn lại\s+của)',re.I)
 parts=[];pos=0
 for m in marker.finditer(body):
  parts.append((current_scope,current_basis,body[pos:m.start()]))
  current_scope='remainder' if m.group(0).lower().startswith('phần còn lại') else 'partial';current_basis='unspecified_remainder' if current_scope=='remainder' else ('area_and_population' if 'quy mô dân số' in m.group(0).lower() else 'area_only');pos=m.end()
 parts.append((current_scope,current_basis,body[pos:]))
 out=[]
 for scope,scope_basis,segment in parts:
  segment=re.sub(r'\s+sau khi sắp xếp\s+theo quy định tại\s+khoản\s+\d+(?:\s*,\s*khoản\s+\d+)*(?:\s+và\s+khoản\s+\d+)?\s+Điều này.*$','',segment,flags=re.I)
  segment=segment.strip(' ,')
  segment=re.sub(r'^(?:và\s+)?(?:các\s+)?','',segment,flags=re.I)
  segment=re.sub(r'\s+và\s*$','',segment,flags=re.I)
  if not segment:continue
  chunks=[];buf='';level=0;i=0
  while i<len(segment):
   ch=segment[i]
   if ch=='(':level+=1
   if ch==')':level-=1
   if level<0:return None
   if level==0 and ch==',':chunks.append(buf.strip());buf='';i+=1;continue
   if level==0 and segment[i:i+4].lower()==' và ':chunks.append(buf.strip());buf='';i+=4;continue
   buf+=ch;i+=1
  chunks.append(buf.strip())
  if level:return None
  kind=None
  for chunk in chunks:
   chunk=re.sub(r'^(?:và\s+)?(?:các\s+)?','',chunk.strip(),flags=re.I)
   if not chunk:continue
   m=re.match(r'^(xã|phường|thị trấn)\s+(.+)$',chunk,re.I)
   if m:kind=m.group(1).lower();name=m.group(2).strip()
   else:
    if not kind:return None
    name=chunk
   if not name or re.search(r'\b(?:sắp xếp|diện tích|quy mô|phần còn lại|một phần|khoản|điều này|thành xã|của|các)\b',name,re.I):return None
   if re.search(r'\d',name) and kind!='phường':return None
   out.append({'object':kind+' '+name,'scope':scope,'scope_basis':scope_basis,'explicit_locality_qualifier':bool(re.search(r'\([^)]*(?:huyện|thành phố|thị xã|tỉnh)[^)]*\)',name,re.I)),'identity_status':'requires_independent_identification'})
 if not out or len({x['object'].casefold() for x in out})!=len(out):return None
 return out
