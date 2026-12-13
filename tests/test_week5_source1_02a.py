import csv,hashlib,json,sys
from pathlib import Path
import pytest
from src.week5_pipeline import save_temp_registry
from scripts.week5_source1_02a import extract_strict_partial,extend_source1_registry,registry_for_run


def test_partial_scope_and_multi_unit_conservative():
 q='Sắp xếp toàn bộ diện tích tự nhiên, quy mô dân số của xã An A và một phần diện tích tự nhiên, quy mô dân số của xã An B thành xã mới có tên gọi là xã An C.'
 parsed=extract_strict_partial(q)
 assert parsed==[('xã An A','toàn bộ','xã An A'),('xã An B','một phần','một phần diện tích tự nhiên, quy mô dân số của xã An B')]
 assert extract_strict_partial(q.replace('xã An A và','xã An A, xã An D và')) is None


def test_registry_load_reuse_and_same_names_distinct(tmp_path):
 old=tmp_path/'previous.json';save_temp_registry(old,{})
 base={'name':'xã Hy Cương','jurisdiction':'Phú Thọ','source_url':'https://example.gov.vn/nq','identity_evidence':'điều 1','identity_verified':True}
 entries=[{**base,'role':'old','resolved_identity_key':'phutho-hycuong-old'},{**base,'role':'new','resolved_identity_key':'phutho-hycuong-new'}]
 first=extend_source1_registry(old,entries);assert len({v['id'] for v in first.values()})==2
 snapshot=tmp_path/'next.json';save_temp_registry(snapshot,first)
 second=extend_source1_registry(snapshot,list(reversed(entries)))
 assert first==second and old.read_text(encoding='utf8')=='{}'
 changed=extend_source1_registry(snapshot,[{**entries[0],'source_url':'https://example.gov.vn/other'}])
 assert changed['phutho-hycuong-old']['id']==first['phutho-hycuong-old']['id']
 with pytest.raises(ValueError):extend_source1_registry(snapshot,[{**entries[0],'role':'new'}])
 with pytest.raises(ValueError):registry_for_run(None)
 with pytest.raises(ValueError):extend_source1_registry(snapshot,[{**base,'role':'new','identity_verified':False}])


def test_run_coverage_reproducibility_and_input_hashes(tmp_path,monkeypatch):
 import scripts.week5_source1_02a as pipe
 from src.week5_pipeline import adapt,REQUIRED
 root=tmp_path; base=root/'data/week5';work=base/'work';source=base/'source1';work.mkdir(parents=True);source.mkdir()
 quote='Sắp xếp toàn bộ diện tích tự nhiên, quy mô dân số của xã An A và một phần diện tích tự nhiên, quy mô dân số của xã An B thành xã mới có tên gọi là xã An C.'
 quote2='Đổi tên xã Khác thành xã Mới.'
 clauses=[{'resolution':'1654','clause':'1','province':'An Giang','subject_candidate':'xã An C','quote':quote,'url':'https://example.gov.vn/nq'},
          {'resolution':'1654','clause':'2','province':'An Giang','subject_candidate':'','quote':quote2,'url':'https://example.gov.vn/nq'}]
 unresolved=[{'resolution':x['resolution'],'clause':x['clause'],'reason':'fixture','quote':x['quote'],'doc_url':x['url']} for x in clauses]
 def outcsv(name, rows, fields):
  with (work/name).open('w',encoding='utf-8-sig',newline='') as f:
   w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
 outcsv('source1_clauses.csv',clauses,clauses[0].keys())
 outcsv('source1_origin_unresolved.csv',unresolved,unresolved[0].keys())
 old={'fact_id':'S1-1654-001-parent'}
 outcsv('source1_parent_candidates.csv',[old],old.keys())
 outcsv('source1_origin_candidates.csv',[],old.keys())
 registry=[]
 for i in range(1654,1688):
  registry.append({'resolution':str(i),'url':'https://example.gov.vn/nq','status':'downloaded'})
  (source/f'{i}.txt').write_text(f'{i} Điều 1.\n{quote}\n{quote2}\nĐiều 2. có hiệu lực từ ngày được thông qua',encoding='utf8')
 (source/'manifest.json').write_text(json.dumps(registry),encoding='utf8')
 prior=base/'runs/prompt01_20261208_final';prior.mkdir(parents=True)
 row={'fact_id':'S1-1654-001-parent','source_id':'1','domain':'hành chính','relation':'thuộc','label':'New_candidate','subject':'xã An C','subject_qid':'','object':'An Giang','object_qid':'','effective_date':'','passed_date':'','doc_url':'https://example.gov.vn/nq','quote':quote,'check_result':'not_checked'}
 f=adapt(row,'source1_parent',2,'fixture.csv')
 (prior/'facts.jsonl').write_text(json.dumps(f.model_dump(mode='json'),ensure_ascii=False)+'\n',encoding='utf8')
 inputs=list(work.iterdir())+list(source.iterdir())+[prior/'facts.jsonl']
 before={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}
 monkeypatch.setattr(pipe,'ROOT',root)
 for name in ('a','b'):
  (base/'runs'/name).mkdir();monkeypatch.setattr(sys,'argv',['source1','--run-id',name]);pipe.main()
 a=base/'runs/a';b=base/'runs/b';m=json.loads((a/'manifest_02a.json').read_text(encoding='utf8'))
 assert m['unresolved_input']==m['processed']+m['out_of_scope']+m['needs_review']==2
 assert (m['processed'],m['needs_review'],m['new_candidate_rows'])==(1,1,2)
 facts=[json.loads(x) for x in (a/'source1_candidates.jsonl').read_text(encoding='utf8').splitlines()]
 assert len(facts)==3 and len({f['fact_id'] for f in facts})==3
 assert all(all(k in x for k in REQUIRED) and x['check_result']=='not_checked' for x in facts)
 assert facts[-1]['provenance'][0]['contribution_scope']=='một phần'
 assert len(m['sources'])==34
 assert (a/'source1_candidates.jsonl').read_bytes()==(b/'source1_candidates.jsonl').read_bytes()
 assert (a/'clause_review.jsonl').read_bytes()==(b/'clause_review.jsonl').read_bytes()
 assert before=={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}
 with pytest.raises(FileExistsError):pipe.main()

