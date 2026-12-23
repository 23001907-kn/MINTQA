from pathlib import Path
p=Path('data/week5/delivery_current/summary.py');s=p.read_text(encoding='utf8')
a="'candidate_ids':len(facts),'labels':dict(collections.Counter(x['label'] for x in facts))";b="'candidate_ids':len(facts),'both_qid_syntax_present':sum(bool(re.fullmatch(r'Q[1-9][0-9]*',str(x.get('subject_qid'))) and re.fullmatch(r'Q[1-9][0-9]*',str(x.get('object_qid')))) for x in facts),'labels':dict(collections.Counter(x['label'] for x in facts))";assert a in s;s=s.replace(a,b)
a="'Ngày có trường chưa đồng nghĩa ngày hiệu lực fact đã xác minh.'";b="f\"{z['both_qid_syntax_present']} ID có hai trường dạng QID; chưa tính là QID xác minh.\",'Ngày có trường chưa đồng nghĩa ngày hiệu lực fact đã xác minh.'";assert a in s;s=s.replace(a,b)
p.write_text(s,encoding='utf8')
