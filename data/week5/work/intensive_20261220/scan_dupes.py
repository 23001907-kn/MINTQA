import json,pathlib,collections
p=pathlib.Path('data/week5');w=p/'work/intensive_20261220';read=lambda f:[json.loads(s) for s in f.read_text(encoding='utf8').splitlines() if s.strip()];cross=read(w/'crosswalk_matched_reference.jsonl');groups=collections.defaultdict(list)
for x in cross:groups[(x['subject_global_id'],x['old_code_reference'])].append(x['fact_id'])
d=[{'subject':k[0],'object_old_code':k[1],'fact_ids':v} for k,v in groups.items() if len(v)>1];print('duplicates',len(d),'excess',sum(len(x['fact_ids'])-1 for x in d));print(d[:8]);(w/'crosswalk_candidate_duplicates.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
