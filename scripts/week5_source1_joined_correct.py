"""Split source candidates that joined two legal units; reference the official Gazette text."""
import pathlib,json,re,copy,unicodedata
from scripts.week5_source1_parser_experimental import parse,norm
P=pathlib.Path('data/week5/work/source1_batch_stage_20261213_v2');B=pathlib.Path('data/week5/runs/week5_completion_20261213/candidate_facts.jsonl')
gaz={(x['resolution'],x['clause']):x for x in (json.loads(s) for s in (P/'gazette_clause_comparison_v3.jsonl').read_text(encoding='utf8').splitlines()) if x['status']!='EXTRA_OFFICIAL_CLAUSE'}
def base(s):return norm(re.sub(r'\s*\(trước sắp xếp;.*$','',s,flags=re.I)).casefold()
out=[];n=0
for x in (json.loads(s) for s in B.read_text(encoding='utf8').splitlines()):
 if x.get('source_id')!='1' or x.get('relation')!='hình thành từ' or not re.search(r'vàcác|vàxã|vàphường',x.get('object',''),re.I):continue
 m=re.match(r'S1-(\d+)-(\d+)-',x['fact_id']);assert m
 key=(m[1],int(m[2]));
 if key==('1687',59):continue
 g=gaz[key];pred=parse(g['official_clause_text']);assert pred,(key,'parser failure')
 obj=base(x['object']);frags=re.split(r'\s+và(?=các|xã|phường)',obj,flags=re.I);assert len(frags)==2,(key,obj)
 frags[1]=re.sub(r'^các\s+','',frags[1]);matched=[]
 for f in frags:
  hits=[p for p in pred if base(p['object'])==f];assert len(hits)==1,(key,f,pred);matched.append(hits[0])
 for i,p in enumerate(matched):
  row=copy.deepcopy(x);row['fact_id']=x['fact_id'] if i==0 else x['fact_id']+'-split2-review';row['object']=p['object']+' (trước sắp xếp; cần định danh)';row['object_qid']=None;row['quote']=' '.join(g['official_clause_text'].split());row['check_result']='UNVERIFIED';row['fail_reason']=None
  row['source_correction']={'reason':'Bản cũ ghép hai đơn vị vào cùng object; văn bản Công báo tách rõ.','prior_fact_id':x['fact_id'],'prior_object':x['object'],'gazette_pdf':g['official_gazette_file'],'gazette_pdf_sha256':g['official_gazette_pdf_sha256'],'article':1,'clause':key[1],'is_new_candidate':i==1,'dedup_status':'PENDING','identity_and_wikidata_status':'UNVERIFIED'};out.append(row)
 n+=1
assert n==14,(n,len(out))
(P/'source1_joined_object_correction_overlay.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in out),encoding='utf8')
print('malformed objects split',n,'corrected copies',n,'additional candidate records',n)