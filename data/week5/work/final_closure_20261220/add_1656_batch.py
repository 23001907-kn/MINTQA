import json
from pathlib import Path
p=Path('data/week5');w=p/'work/final_closure_20261220';f=p/'delivery_current/candidate_facts_20_fields.jsonl';rows=[json.loads(s) for s in f.read_text(encoding='utf8').splitlines()];ids={x['fact_id'] for x in rows};audit=[json.loads(s) for s in (p/'work/sprint06_20261218/automated_clause_reconciliation.jsonl').read_text(encoding='utf8').splitlines()]
clauses={
13:['phường Cát Linh','phường Điện Biên','phường Thành Công','phường Ô Chợ Dừa','phường Trung Liệt','phường Hàng Bột','phường Văn Miếu - Quốc Tử Giám'],
18:['phường Giáp Bát','phường Phương Liệt','phường Mai Động','phường Minh Khai (quận Hai Bà Trưng)','phường Đồng Tâm','phường Trương Định','phường Hoàng Văn Thụ','phường Tân Mai','phường Tương Mai','phường Vĩnh Hưng'],
19:['phường Định Công','phường Hoàng Liệt','phường Thịnh Liệt','xã Tân Triều','xã Thanh Liệt','phường Đại Kim','phường Giáp Bát'],
21:['phường Thịnh Liệt','phường Yên Sở','xã Tứ Hiệp','phường Hoàng Liệt','phường Trần Phú'],
24:['phường Khương Mai','phường Thịnh Liệt','phường Phương Liệt','phường Định Công','phường Khương Đình','phường Khương Trung'],
30:['phường Minh Khai (quận Bắc Từ Liêm)','phường Tây Tựu','xã Kim Chung (huyện Hoài Đức)'],
32:['phường Xuân Đỉnh','phường Cổ Nhuế 1','phường Xuân La','phường Xuân Tảo'],
36:['phường Phương Canh','phường Xuân Phương','phường Đại Mỗ','phường Tây Mỗ','xã Vân Canh','phường Minh Khai (quận Bắc Từ Liêm)','phường Phúc Diễn'],
39:['phường Cự Khối','phường Phúc Đồng','phường Thạch Bàn','xã Bát Tràng','phường Long Biên','phường Bồ Đề','phường Gia Thụy'],
42:['phường Thạch Bàn','xã Cổ Bi','phường Giang Biên','phường Việt Hưng','phường Phúc Lợi','phường Phúc Đồng'],
44:['phường Dương Nội','phường Phú La','phường Yên Nghĩa','xã La Phù','phường Đại Mỗ','phường La Khê'],
48:['xã Tả Thanh Oai','phường Đại Kim','phường Thanh Xuân Bắc','phường Hạ Đình','phường Văn Quán','xã Thanh Liệt','xã Tân Triều'],
52:['thị trấn Văn Điển','xã Ngũ Hiệp','xã Vĩnh Quỳnh','xã Yên Mỹ','xã Duyên Hà','xã Tứ Hiệp','phường Yên Sở'],
53:['xã Tam Hiệp (huyện Thanh Trì)','xã Hữu Hòa','phường Kiến Hưng','thị trấn Văn Điển','xã Tả Thanh Oai','xã Vĩnh Quỳnh'],
54:['xã Vạn Phúc','xã Liên Ninh','xã Ninh Sở','xã Đông Mỹ','xã Duyên Thái','xã Ngũ Hiệp','xã Yên Mỹ','xã Duyên Hà'],
74:['xã Mỹ Xuyên','xã Phúc Lâm','xã Thượng Lâm','xã Tuy Lai','xã Đồng Tâm'],
82:['xã Cam Thượng','xã Đông Quang','xã Tiên Phong','xã Thụy An','thị trấn Tây Đằng','xã Chu Minh'],
86:['xã Ba Trại','xã Tản Lĩnh','xã Thụy An','xã Cẩm Lĩnh'],
105:['xã Đông La','phường Dương Nội','xã An Khánh','xã La Phù','xã Song Phương','xã Vân Côn','xã An Thượng'],
107:['xã Hạ Mỗ','xã Tân Hội','xã Liên Hà (huyện Đan Phượng)','xã Hồng Hà','xã Liên Hồng','xã Liên Trung','xã Văn Khê','phường Tây Tựu','xã Tân Lập'],
108:['xã Phương Đình','xã Trung Châu','xã Thọ Xuân','xã Thọ An','xã Hồng Hà','xã Tiến Thịnh'],
109:['xã Dương Xá','xã Kiêu Kỵ','thị trấn Trâu Quỳ','phường Thạch Bàn','xã Phú Sơn (huyện Gia Lâm)','xã Cổ Bi','xã Đa Tốn','xã Bát Tràng'],
110:['xã Dương Quang','xã Lệ Chi','xã Đặng Xá','xã Phú Sơn (huyện Gia Lâm)'],
111:['xã Kim Đức','phường Cự Khối','phường Thạch Bàn','thị trấn Trâu Quỳ','xã Đa Tốn','xã Bát Tràng'],
113:['xã Thụy Lâm','xã Vân Hà','xã Xuân Nộn','thị trấn Đông Anh','xã Liên Hà (huyện Đông Anh)','xã Dục Tú','xã Nguyên Khê','xã Uy Nỗ','xã Việt Hùng'],
116:['xã Võng La','xã Kim Chung (huyện Đông Anh)','xã Đại Mạch','xã Kim Nỗ','xã Tiền Phong (huyện Mê Linh)','xã Hải Bối'],
117:['xã Tàm Xá','xã Xuân Canh','xã Vĩnh Ngọc','xã Kim Chung (huyện Đông Anh)','xã Hải Bối','xã Kim Nỗ'],
119:['xã Chu Phan','xã Hoàng Kim','xã Liên Mạc','xã Thạch Đà','xã Văn Khê','xã Tiến Thịnh','xã Trung Châu','xã Thọ Xuân','xã Thọ An','xã Hồng Hà'],
120:['xã Tam Đồng','xã Tiến Thắng','xã Tự Lập','xã Đại Thịnh','xã Kim Hoa','xã Thanh Lâm','xã Văn Khê','xã Thạch Đà'],
122:['thị trấn Sóc Sơn','xã Tân Minh','xã Đông Xuân (huyện Sóc Sơn)','xã Phù Lỗ','xã Phù Linh','xã Tiên Dược','xã Mai Đình','xã Phú Minh','xã Quang Tiến']}
added=[]
for n,names in clauses.items():
 par=next(x for x in rows if x['fact_id']==f'S1-1656-{n:03}-parent');quote=next(x['source_quote'] for x in audit if x['resolution']=='1656' and x['clause']==n).replace('\n',' ')
 existing=[x for x in rows if x['subject']==par['subject'] and x['relation']=='hình thành từ'];assert not existing,(n,len(existing))
 for i,name in enumerate(names,1):
  x=par.copy();x.update(fact_id=f'S1-1656-{n:03}-origin-closure-{i:02}',relation='hình thành từ',object=name+' (trước sắp xếp; cần định danh)',quote=quote,label_source='official_doc');assert x['fact_id'] not in ids;rows.append(x);added.append(x['fact_id'])
f.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows),encoding='utf8');e={'clauses':list(clauses),'added_fact_ids':added,'source':'data/week5/work/sprint06_20261218/automated_clause_reconciliation.jsonl','method':'Manual enumeration against signed clause text; whole/partial/remainder wording retained in quote. No Wikidata, semantic identity, global dedup or C1-C5 verdict implied.','remaining':'Resolution 1656 still requires review of all earlier exceptions, complete scope and dedup.'};(w/'nq1656_batch_added.json').write_text(json.dumps(e,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print('clauses',len(clauses),'added',len(added),'total',len(rows))
