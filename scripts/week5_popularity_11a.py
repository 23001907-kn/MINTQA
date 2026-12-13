import csv,json,pathlib,hashlib,re,collections,random,datetime,os,shutil,argparse
parser=argparse.ArgumentParser()
parser.add_argument('--output',default='data/week5/runs/prompt11a_20261209')
args=parser.parse_args()
P=pathlib.Path('data/week34_vietnam');O=pathlib.Path(args.output)
if (O/'sample.jsonl').exists():raise SystemExit('output already exists; refusing overwrite')
props='P17 P27 P495 P131 P36 P6 P488 P169 P286 P35 P39 P57 P50 P159 P19 P20'.split(); restrict=set(props[:3]); files=sorted((P/'popularity_raw').glob('entities_*.json')); assert len(files)==20
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
entities={};orig={}
for f in files:
 j=json.loads(f.read_text(encoding='utf8'))
 for q,e in j.get('entities',{}).items():entities[q]=e;orig[q]=str(f)
subjects={r['qid']:r for r in csv.DictReader((P/'sample_1000.csv').open(encoding='utf-8-sig'))}
raw=collections.Counter();bad=collections.Counter();pool={}
for q,e in sorted(entities.items()):
 for prop in props:
  for claim in e.get('claims',{}).get(prop,[]):
   raw[prop]+=1;snak=claim.get('mainsnak',{});dv=snak.get('datavalue',{});val=dv.get('value',{});obj=val.get('id') if isinstance(val,dict) else None
   if claim.get('rank')=='deprecated':bad['deprecated']+=1;continue
   if dv.get('type')!='wikibase-entityid' or val.get('entity-type')!='item' or not re.fullmatch(r'Q[1-9][0-9]*',obj or '') or not re.fullmatch(r'Q[1-9][0-9]*',q):bad['not_valid_item_value']+=1;continue
   if q not in subjects:bad['subject_not_in_sample']+=1;continue
   key=(q,prop,obj); prov={'statement_id':claim.get('id'),'rank':claim.get('rank'),'qualifiers':claim.get('qualifiers',{}),'cache_file':orig[q]}
   if key in pool:pool[key]['provenance'].append(prov);bad['duplicate_triple']+=1;continue
   item=entities.get(obj,{});sitelinks=item.get('sitelinks',{});pool[key]={'fact_id':'wikidata_'+hashlib.sha256('|'.join(key).encode()).hexdigest(),'subject_qid':q,'property_id':prop,'object_qid':obj,'subject_group':subjects[q]['group'],'subject_viwiki':subjects[q]['title_viwiki'],'object_viwiki':sitelinks.get('viwiki',{}).get('title'),'subject_identity':'cached_wikidata_entity','object_identity':'typed_item_id_in_cached_claim' if obj not in entities else 'cached_wikidata_entity','object_independently_checked':obj in entities,'provenance':[prov]}
buckets={p:[] for p in props}
for x in pool.values():buckets[x['property_id']].append(x)
rng=random.Random(20261204)
for p in props:buckets[p].sort(key=lambda x:(x['subject_qid'],x['object_qid']));rng.shuffle(buckets[p])
def choose(pp,n):
 chosen=[];i=0
 while len(chosen)<n and any(buckets[p] for p in pp):
  for p in pp:
   if buckets[p] and len(chosen)<n:chosen.append(buckets[p].pop())
 return chosen
sample=choose(props[:3],200)+choose(props[3:],800);sample.sort(key=lambda x:x['fact_id'])
def out(name,obj):(O/name).write_text(json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf8')
def outj(name,rows):(O/name).write_text(''.join(json.dumps(x,ensure_ascii=False,sort_keys=True)+'\n' for x in rows),encoding='utf8')
outj('sample.jsonl',sample)
measure=[]
for x in sample:
 measure.append({'fact_id':x['fact_id'],'subject_qid':x['subject_qid'],'property_id':x['property_id'],'object_qid':x['object_qid'],'t1':{'value':None,'status':'snapshot_unavailable','snapshot_date':None},'y2026':{'value':None,'status':'missing_data','snapshot_date':'2026-11-01','reason':'dump exists; revised scan for selected facts and alias/redirect verification not performed'},'identity':'object cached' if x['object_independently_checked'] else 'object independently unverified','method':'project formula sentence co-occurrence, counts not yet computed','evidence':x['provenance']})
outj('fact_pop_status.jsonl',measure)
dump=P/'viwiki-20261101-pages-articles.xml.bz2';dump_hash=sha(dump)
stats={'raw_claims_allowed_properties':sum(raw.values()),'raw_by_property':dict(raw),'unique_triples':len(pool),'unique_by_property':dict(collections.Counter(x['property_id'] for x in pool.values())),'excluded_or_dedup':dict(bad),'sample_count':len(sample),'sample_by_property':{p:sum(x['property_id']==p for x in sample) for p in props},'restricted_count':sum(x['property_id'] in restrict for x in sample),'subjects_unique':len({x['subject_qid'] for x in sample}),'objects_unique':len({x['object_qid'] for x in sample}),'sample_object_cached_count':sum(x['object_independently_checked'] for x in sample),'both_viwiki_mapping_count':sum(bool(x['object_viwiki']) for x in sample),'computed_t1':0,'computed_2026':0,'computed_both':0,'zero_verified':0,'na_t1':len(sample),'na_2026':len(sample),'identity_independently_unverified':sum(not x['object_independently_checked'] for x in sample),'snapshot_unavailable_t1':len(sample),'formula_unresolved':0,'coverage_t1':0,'coverage_2026':0}
out('statistics.json',stats)
inputs=files+[P/'sample_1000.csv',P/'fact_pairs_candidate.csv',P/'fact_pop_20261101.csv',P/'fact_pop_metadata.json',pathlib.Path('scripts/week34_vietnam_fact_pop.py'),pathlib.Path('DINH_HUONG_MINTQA_VI.md'),O/'selection_policy_locked.json']
manifest={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'seed':20261204,'algorithm':'stratified round-robin by property after shuffling sorted triples with Python random.Random','input_sha256':{str(f):sha(f) for f in inputs},'sample_sha256':sha(O/'sample.jsonl'),'dump_2026':{'path':str(dump),'source_url':'https://dumps.wikimedia.org/viwiki/20261101/viwiki-20261101-pages-articles.xml.bz2','bytes':dump.stat().st_size,'sha256':dump_hash,'mtime_local':datetime.datetime.fromtimestamp(dump.stat().st_mtime).isoformat(),'method':'existing downloaded compressed dump; not rescanned for this new sample'},'snapshot_t1':{'exact_time_utc':'2024-12-31T16:59:59Z','source_url_attempts':['https://dumps.wikimedia.org/viwiki/20241220/','https://dumps.wikimedia.org/viwiki/20250101/','https://dumps.wikimedia.org/other/mediawiki_content_history/'],'result':'December and January directory web requests returned Internal Error; not proof unavailable; alternative history listing accessible but no usable corpus identified'},'free_disk_bytes':shutil.disk_usage('.').free,'limits':['Subject records cached but exact query timestamp not recorded; file modification time is not source snapshot timestamp','Most object IDs have not been independently checked','Old count algorithm uses approximations and is not safely transferable to new sample','No complete historical corpus available locally','Qualifiers retained but statement semantic equivalence not verified']}
out('manifest.json',manifest)
print(json.dumps({'stats':stats,'sample_sha256':manifest['sample_sha256'],'dump_sha256':dump_hash},ensure_ascii=False,indent=2))
