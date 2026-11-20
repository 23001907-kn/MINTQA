"""Rebuild the MINTQA question bank from real QA JSONL datasets."""
from __future__ import annotations
import argparse,csv,json,os,re,subprocess,tempfile,sys,zipfile
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def rank(path: Path):
 s=path.as_posix().lower()
 m=re.search(r'batch[_-]?(\d+)',s)
 if m:return (2000+int(m.group(1)),s)
 if 'relabelled_08' in s or 'multidoc_08' in s:return (1800,s)
 if '/pilot/' in s:return (1600,s)
 if '05c' in s:return (1503,s)
 if '05b' in s:return (1502,s)
 if 'validated_05a' in s:return (1501,s)
 if '04b' in s:return (1402,s)
 return (1401,s)

def valid_text(v):
 return isinstance(v,str) and bool(v.strip()) and not ('\ufffd' in v or v.count('?')>=3)

def discover():
 paths=[]
 for folder in ('data/pilot','data/drafts','data/expanded'):
  for p in (ROOT/folder).rglob('*.jsonl'):
   if any(x.lower() in {'runs','tests','test','fixtures','snapshots','__pycache__'} for x in p.relative_to(ROOT).parts):continue
   if p.name.lower().startswith('mintqa_vi'):
    paths.append(p)
 return sorted(paths,key=lambda p:rank(p.relative_to(ROOT)))

def norm_list(v):
 if isinstance(v,list): return [str(x) if not isinstance(x,dict) else json.dumps(x,ensure_ascii=False,sort_keys=True) for x in v]
 return [str(v)] if v else []

def parse():
 entries=[];invalid=[]
 for p in discover():
  rel=p.relative_to(ROOT).as_posix()
  with p.open(encoding='utf-8-sig') as f:
   for ln,line in enumerate(f,1):
    if not line.strip():continue
    try:
     outer=json.loads(line);d=outer.get('draft',outer)
     if not isinstance(d,dict):raise ValueError('not an object')
     q=d.get('question',d.get('question_vi'));ans=d.get('answer',d.get('answer_vi'));ident=d.get('id',d.get('sample_id'));chain=d.get('chain_id')
     if not all(isinstance(x,str) and x.strip() for x in (ident,chain,q,ans)):raise ValueError('missing QA fields')
     hop=d.get('hop_count',d.get('num_hops'))
     if not isinstance(hop,int) or not 1<=hop<=4:raise ValueError('invalid hop count')
     refs=d.get('evidence_references',d.get('evidence_passages',d.get('evidence',[]))) or []
     urls=[]
     for e in refs:
      if isinstance(e,dict):
       u=e.get('source_url') or e.get('url')
       if u and u not in urls:urls.append(u)
     for u in d.get('evidence_urls',[]) or []:
      if u and u not in urls:urls.append(str(u))
     fields={'qa_id':ident,'chain_id':chain,'question':q,'answer':ans,'hop':hop,
       'quality':outer.get('quality_status',d.get('quality_status','')),
       'verification':outer.get('review_status',d.get('review_status','')),
       'domain':outer.get('domain',d.get('domain',d.get('knowledge_type',''))) or '',
       'subquestions':norm_list(d.get('subquestions',d.get('subquestions_vi',[]))),
       'intermediate':norm_list(d.get('intermediate_answers',d.get('subanswers',[]))),
       'reasoning':outer.get('retrieval_classification',d.get('retrieval_classification',d.get('structural_multihop',d.get('semantic_validation_status','')))) or '',
       'urls':urls,'notes':[],'path':rel,'line':ln,'rank':rank(p.relative_to(ROOT))}
     for v in (outer.get('quality_reason'),outer.get('shortcut_assessment'),d.get('shortcut_assessment'),outer.get('ambiguity_notes'),d.get('ambiguity_notes')):
      if valid_text(v) and v not in fields['notes']:fields['notes'].append(v)
     for v in d.get('warning_reasons',[]) or []:
      if isinstance(v,str) and v not in fields['notes']:fields['notes'].append(v)
     if not valid_text(q) and valid_text(outer.get('original_question')):
      fields['question']=outer['original_question'];fields['notes'].append('Câu đã khôi phục từ original_question do bản nguồn lỗi mã hóa.')
     entries.append(fields)
    except (ValueError,KeyError,TypeError,json.JSONDecodeError) as e:invalid.append(f'{rel}:{ln}: {e}')
 if invalid:raise ValueError('Không thể đọc QA, cần kiểm tra: '+'; '.join(invalid))
 groups={};id_index={};chain_index={}
 for e in entries:
  byid=id_index.get(e['qa_id']);bychain=chain_index.get(e['chain_id'])
  if byid is not None and bychain is not None and byid!=bychain:raise ValueError('ID/chain liên kết hai nhóm khác nhau')
  key=byid or bychain or e['qa_id'];groups.setdefault(key,[]).append(e);id_index[e['qa_id']]=key;chain_index[e['chain_id']]=key
 result=[]
 review={}
 review_path=ROOT/'data/pilot/review_sheet.csv'
 if review_path.exists():
  with review_path.open(encoding='utf-8-sig',newline='') as f: review={r['qa_id']:r for r in csv.DictReader(f)}
 for group in groups.values():
  group.sort(key=lambda e:e['rank']);latest=group[-1];merged=dict(latest)
  for field in ('question','answer','quality','verification','domain','reasoning'):
   for e in reversed(group):
    if valid_text(e[field]):merged[field]=e[field];break
  for field in ('subquestions','intermediate','urls'):
   for e in reversed(group):
    if e[field]:merged[field]=e[field];break
  merged['quality']=merged['quality'] or 'CHƯA PHÂN LOẠI'
  merged['verification']=merged['verification'] or 'CHƯA GHI NHẬN'
  merged['sources']=list(dict.fromkeys(f"{e['path']}:{e['line']}" for e in reversed(group)))
  notes=list(latest['notes']);rr=review.get(merged['qa_id'])
  if rr and rr.get('recommendation'):notes.append('Khuyến nghị Phase 07: '+rr['recommendation']+' (không phải quyết định của người review).')
  aliases=list(dict.fromkeys(e['qa_id'] for e in group if e['qa_id']!=merged['qa_id']))
  if aliases:notes.append('QA ID phiên bản trước: '+', '.join(aliases))
  if not valid_text(latest['question']):notes.append('Câu gốc lỗi mã hóa; dùng phiên bản đọc được cùng chain.')
  merged['notes']=notes;result.append(merged)
 ids=[r['qa_id'] for r in result]
 if len(ids)!=len(set(ids)):raise ValueError('Trùng QA ID sau khi gộp')
 result.sort(key=lambda x:({'KEEP_DRAFT':0,'REVISE':1,'REJECT':2}.get(x['quality'],3),-x['rank'][0],x['question'].casefold()))
 stats={'rows_in':len(entries),'unique':len(result),'duplicates':len(entries)-len(result),'quality':dict(Counter(x['quality'] for x in result)),'hops':dict(Counter(str(x['hop']) for x in result)),'sources':[p.relative_to(ROOT).as_posix() for p in discover()]}
 return result,stats

def add_hyperlinks(path, rows):
 # Excel cells contain every URL; the first URL is the clickable link.
 main_ns = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
 rel_ns = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
 pkg_ns = 'http://schemas.openxmlformats.org/package/2006/relationships'
 ET.register_namespace('x', main_ns); ET.register_namespace('r', rel_ns)
 sheet_name = 'xl/worksheets/sheet1.xml'; rel_name = 'xl/worksheets/_rels/sheet1.xml.rels'
 with zipfile.ZipFile(path, 'r') as z:
  files = {i.filename: z.read(i.filename) for i in z.infolist()}
 sheet = ET.fromstring(files[sheet_name]); rels = ET.fromstring(files[rel_name])
 links = ET.Element(f'{{{main_ns}}}hyperlinks')
 for index, row in enumerate(rows, 6):
  if not row['urls']: continue
  rid = f'rIdMINTQA{index}'
  ET.SubElement(links, f'{{{main_ns}}}hyperlink', {'ref':f'J{index}', f'{{{rel_ns}}}id':rid})
  ET.SubElement(rels, f'{{{pkg_ns}}}Relationship', {'Id':rid, 'Type':rel_ns+'/hyperlink', 'Target':row['urls'][0], 'TargetMode':'External'})
 if len(links):
  insert_at = next((i for i,e in enumerate(sheet) if e.tag in {f'{{{main_ns}}}pageMargins', f'{{{main_ns}}}tableParts'}), len(sheet))
  sheet.insert(insert_at, links)
 files[sheet_name] = ET.tostring(sheet, encoding='utf-8', xml_declaration=True)
 files[rel_name] = ET.tostring(rels, encoding='utf-8', xml_declaration=True)
 temp = path.with_suffix('.tmp.xlsx')
 with zipfile.ZipFile(temp, 'w', compression=zipfile.ZIP_DEFLATED) as z:
  for name, data in files.items(): z.writestr(name, data)
 temp.replace(path)

def main():
 if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',default='data/MINTQA_QUESTION_BANK.xlsx');a=p.parse_args()
 rows,stats=parse()
 deps=Path(os.environ.get('MINTQA_NODE_DEPS',str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node')))
 exe=deps/'bin/node.exe' if os.name=='nt' else deps/'bin/node';mods=deps/'node_modules'
 if not exe.exists() or not (mods/'@oai/artifact-tool').exists():raise RuntimeError('Không tìm thấy Node/artifact-tool; đặt MINTQA_NODE_DEPS tới thư mục runtime Node.')
 out=Path(a.output);out=out if out.is_absolute() else ROOT/out;out.parent.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(prefix='mintqa_bank_') as temp:
  t=Path(temp);payload=t/'records.json';payload.write_text(json.dumps({'records':rows,'stats':stats},ensure_ascii=False),encoding='utf8')
  subprocess.run([str(exe),str(ROOT/'scripts/build_question_bank.mjs'),str(payload),str(out),str(mods),str(t/'preview.png')],cwd=ROOT,check=True)
  add_hyperlinks(out, rows)
  sidecar=Path(str(out)+'.inspect.ndjson')
  if sidecar.exists(): sidecar.unlink()
 print(json.dumps(stats,ensure_ascii=False,indent=2))
if __name__=='__main__':main()