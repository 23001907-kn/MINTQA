import json, hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1]
D=R/'data/week5/runs/prompt05a_20261209'
data=json.loads(r'''{"names1":"B\u1ed9 Qu\u1ed1c ph\u00f2ng|B\u1ed9 C\u00f4ng an|B\u1ed9 Ngo\u1ea1i giao|B\u1ed9 N\u1ed9i v\u1ee5|B\u1ed9 T\u01b0 ph\u00e1p|B\u1ed9 T\u00e0i ch\u00ednh|B\u1ed9 C\u00f4ng Th\u01b0\u01a1ng|B\u1ed9 K\u1ebf ho\u1ea1ch v\u00e0 \u0110\u1ea7u t\u01b0|B\u1ed9 Lao \u0111\u1ed9ng - Th\u01b0\u01a1ng binh v\u00e0 X\u00e3 h\u1ed9i|B\u1ed9 Giao th\u00f4ng v\u1eadn t\u1ea3i|B\u1ed9 X\u00e2y d\u1ef1ng|B\u1ed9 Th\u00f4ng tin v\u00e0 Truy\u1ec1n th\u00f4ng|B\u1ed9 Gi\u00e1o d\u1ee5c v\u00e0 \u0110\u00e0o t\u1ea1o|B\u1ed9 N\u00f4ng nghi\u1ec7p v\u00e0 Ph\u00e1t tri\u1ec3n n\u00f4ng th\u00f4n|B\u1ed9 T\u00e0i nguy\u00ean v\u00e0 M\u00f4i tr\u01b0\u1eddng|B\u1ed9 Khoa h\u1ecdc v\u00e0 C\u00f4ng ngh\u1ec7|B\u1ed9 V\u0103n h\u00f3a, Th\u1ec3 thao v\u00e0 Du l\u1ecbch|B\u1ed9 Y t\u1ebf","names2":"B\u1ed9 Qu\u1ed1c ph\u00f2ng|B\u1ed9 C\u00f4ng an|B\u1ed9 Ngo\u1ea1i giao|B\u1ed9 N\u1ed9i v\u1ee5|B\u1ed9 T\u01b0 ph\u00e1p|B\u1ed9 T\u00e0i ch\u00ednh|B\u1ed9 C\u00f4ng Th\u01b0\u01a1ng|B\u1ed9 N\u00f4ng nghi\u1ec7p v\u00e0 M\u00f4i tr\u01b0\u1eddng|B\u1ed9 X\u00e2y d\u1ef1ng|B\u1ed9 V\u0103n h\u00f3a, Th\u1ec3 thao v\u00e0 Du l\u1ecbch|B\u1ed9 Khoa h\u1ecdc v\u00e0 C\u00f4ng ngh\u1ec7|B\u1ed9 Gi\u00e1o d\u1ee5c v\u00e0 \u0110\u00e0o t\u1ea1o|B\u1ed9 Y t\u1ebf|B\u1ed9 D\u00e2n t\u1ed9c v\u00e0 T\u00f4n gi\u00e1o","a":"Phan V\u0103n Giang|L\u01b0\u01a1ng Tam Quang|B\u00f9i Thanh S\u01a1n|Ph\u1ea1m Th\u1ecb Thanh Tr\u00e0|Nguy\u1ec5n H\u1ea3i Ninh|Nguy\u1ec5n V\u0103n Th\u1eafng|Nguy\u1ec5n H\u1ed3ng Di\u00ean|Nguy\u1ec5n Ch\u00ed D\u0169ng|\u0110\u00e0o Ng\u1ecdc Dung|Tr\u1ea7n H\u1ed3ng Minh|Nguy\u1ec5n Thanh Ngh\u1ecb|Nguy\u1ec5n M\u1ea1nh H\u00f9ng|Nguy\u1ec5n Kim S\u01a1n|L\u00ea Minh Hoan|\u0110\u1ed7 \u0110\u1ee9c Duy|Hu\u1ef3nh Th\u00e0nh \u0110\u1ea1t|Nguy\u1ec5n V\u0103n H\u00f9ng|\u0110\u00e0o H\u1ed3ng Lan","b":"Phan V\u0103n Giang|L\u01b0\u01a1ng Tam Quang|L\u00ea Ho\u00e0i Trung|\u0110\u1ed7 Thanh B\u00ecnh|Nguy\u1ec5n H\u1ea3i Ninh|Nguy\u1ec5n V\u0103n Th\u1eafng||Tr\u1ea7n \u0110\u1ee9c Th\u1eafng|Tr\u1ea7n H\u1ed3ng Minh|Nguy\u1ec5n V\u0103n H\u00f9ng|Nguy\u1ec5n M\u1ea1nh H\u00f9ng|Nguy\u1ec5n Kim S\u01a1n|\u0110\u00e0o H\u1ed3ng Lan|\u0110\u00e0o Ng\u1ecdc Dung","acting":"L\u00ea M\u1ea1nh H\u00f9ng","ministry":"B\u1ed9 C\u00f4ng Th\u01b0\u01a1ng","review":"Ngu\u1ed3n t\u1ed5ng h\u1ee3p; c\u1ea7n ki\u1ec3m tra ri\u00eang v\u0103n b\u1ea3n g\u1ed1c v\u00e0 li\u00ean t\u1ee5c \u0111\u1ebfn m\u1ed1c."}''')
urls=['https://xaydungchinhsach.chinhphu.vn/danh-sach-thanh-vien-chinh-phu-nhiem-ky-2021-2026-119240829163921063.htm','https://chinhphu.vn/thanh-vien-chinh-phu-qua-cac-thoi-ky-68352?governId=3614']
rows=[]
for moment,key,people,url in [('T1','names1','a',urls[0]),('T2','names2','b',urls[1])]:
 for i,(name,person) in enumerate(zip(data[key].split('|'),data[people].split('|')),1):
  rows.append(dict(slot_id=f'05a-{moment.lower()}-{i:02d}',moment=moment,ministry=name,official_holder_observed=person or None,acting_holder_observed=data['acting'] if moment=='T2' and name==data['ministry'] else None,source_url=url,status='acting_only' if not person else moment.lower()+'_unverified',review=data['review'],effective_date=None,qid=None))
source=R/'data/week5/runs/prompt04a_20261208/agency_inventory.jsonl'
existing=[json.loads(x) for x in source.read_text(encoding='utf-8').splitlines()]
for moment,key in [('T1','names1'),('T2','names2')]:
 assert set(data[key].split('|'))=={x['name'] for x in existing if x['moment']==moment and x['type']==chr(98)+chr(7897)}
assert len(rows)==32 and len({x['slot_id'] for x in rows})==32
with (D/'minister_inventory.jsonl').open('x',encoding='utf-8') as f:
 for row in rows: f.write(json.dumps(row,ensure_ascii=False)+'\n')
stats={'slots_t1':18,'slots_t2':14,'individual_legal_evidence_t1':0,'individual_legal_evidence_t2':0,'facts':0,'review_only':2,'acting_only_t2':1}
(D/'statistics.json').write_text(json.dumps(stats,indent=2)+'\n',encoding='utf-8')
files=[source,R/'data/week5/runs/prompt04d_20261209/facts_corrected.jsonl']
(D/'manifest.json').write_text(json.dumps({'input_sha256':{str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},'status':'PARTIAL'},indent=2)+'\n',encoding='utf-8')
print(json.dumps(stats))

