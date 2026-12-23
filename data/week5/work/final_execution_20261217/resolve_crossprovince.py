import json,pathlib
p=pathlib.Path('data/week5/work/final_execution_20261217/nq1655_185_scope_identity_review.jsonl');rows=[json.loads(s) for s in p.read_text(encoding='utf8').splitlines()];n=0
for r in rows:
 others=r['same_name_pair_province_qualified']
 if others:
  assert all('(Cà Mau, mới 2025)' not in x['subject'] and 'mới 2025)' in x['subject'] for x in others)
  r['cross_resolution_name_collision_result']='DIFFERENT_NEW_SUBJECT_PROVINCE_NOT_DUPLICATE';r['cross_resolution_note']='Các chủ thể mới cùng tên thuộc tỉnh T2 khác nhau; không gộp. Địa bàn chính xác của đơn vị cũ vẫn cần kiểm.';n+=1
assert n==8
p.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows),encoding='utf8');print('8 name-collision candidates excluded as cross-province duplicates')
