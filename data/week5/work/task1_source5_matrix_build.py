import json,pathlib
root=pathlib.Path('data/week5')
def read(p): return [json.loads(s) for s in (root/p).read_text(encoding='utf-8-sig').splitlines() if s.strip()]
provs=read('runs/prompt03a_20261208/province_inventory.jsonl')
a=read('runs/prompt06a_20261209/inventory.jsonl')
b=read('runs/prompt06b_20261209/review.jsonl')
rows=[]
for p in provs:
 for office in ['bí thư tỉnh/thành ủy','chủ tịch UBND']:
  def collect(src): return [x for x in src if x.get('province')==p['subject'] and x.get('office')==office]
  aa,bb=collect(a),collect(b)
  rows.append({'province':p['subject'],'province_type':p['type'],'office':office,'source202_article':p.get('article'),'source202_clause':p.get('clause'),'inventory_06a':aa,'review_06b':bb,'status':'EVIDENCE_REVIEW_REQUIRED' if p['type']!='merged_new' else 'LEGAL_IDENTITY_CONTINUITY_REQUIRED','note':'Nguồn cũ là quan sát, chưa tự chứng minh trạng thái hai mốc hoặc quan hệ Updated.'})
out=root/'work/task1_source25_hanoi_20261213/source5_68_role_matrix.jsonl'
out.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows),encoding='utf-8')
print('positions',len(rows),'preexisting_06a',sum(bool(x['inventory_06a']) for x in rows),'preexisting_06b',sum(bool(x['review_06b']) for x in rows),'merged_pending',sum(x['province_type']=='merged_new' for x in rows))
