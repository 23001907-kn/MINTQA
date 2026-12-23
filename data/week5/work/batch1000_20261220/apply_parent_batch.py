import json,pathlib,sys,re,unicodedata,hashlib
p=pathlib.Path('data/week5');w=p/'work/batch1000_20261220';d=p/'delivery_current';batch=int(sys.argv[1]); assert batch in (1,2,3)
allrows=json.loads((w/'parent_preview.json').read_text(encoding='utf8'))['records']; start=(batch-1)*1000;rs=allrows[start:start+1000];assert len(rs)==(1000 if batch<3 else 960)
file=d/'candidate_facts_20_fields.jsonl';f=[json.loads(s) for s in file.read_text(encoding='utf8').splitlines()];by={x['fact_id']:x for x in f};mapping=w/'parent_mapping.jsonl';existing=[json.loads(s) for s in mapping.read_text(encoding='utf8').splitlines()] if mapping.exists() else [];assert len(existing)==start
cities={'Hà Nội','Hải Phòng','Đà Nẵng','Cần Thơ','Huế'}
for e in rs:
 x=by[e['fact_id']]; old=x['object'];assert old==e['province'] and x['object_qid'] is None and x['check_result']=='UNVERIFIED'
 if old.startswith('Thành phố '):new=old
 elif old in cities:new='thành phố '+old
 else:new='tỉnh '+old
 e['object_before']=old;e['object_after']=new;x['object']=new
assert len(f)==13489 and all(len(x)==20 for x in f)
file.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in f),encoding='utf8');mapping.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in existing+rs),encoding='utf8')
summary={'batch':batch,'attempted':len(rs)+(175 if batch==3 else 0),'resolved':len(rs),'unresolved':175 if batch==3 else 0,'resolutions':len({x['resolution'] for x in rs}),'notes':'No QID or benchmark verification; object updated to formal provincial-level name. Unresolved refers to parent candidates with missing/mismatching evidence only.'}
(w/f'checkpoint_{batch:02}.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(json.dumps(summary,ensure_ascii=False))
