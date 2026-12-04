import json,subprocess,sys,datetime
from pathlib import Path
p=Path('data/week34_vietnam')
status=p/'fact_pop_run_status.json'
def save(state,detail=''):
 status.write_text(json.dumps({'state':state,'detail':detail,'updated_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()},ensure_ascii=False,indent=2),encoding='utf8')
save('running')
try:
 r=subprocess.run([str(Path('.venv/Scripts/python.exe')),'-u','scripts/week34_vietnam_fact_pop.py'])
 if r.returncode:save('failed','fact_pop exit '+str(r.returncode));sys.exit(r.returncode)
 r=subprocess.run([sys.executable,'scripts/week34_vietnam_pop_analyze.py'])
 if r.returncode:save('failed','analysis exit '+str(r.returncode));sys.exit(r.returncode)
 meta=json.loads((p/'fact_pop_metadata.json').read_text(encoding='utf8'))
 report=p/'BAO_CAO_POPULARITY.md'
 with report.open('a',encoding='utf8') as f:
  f.write('\n\n## Cập nhật fact_pop sau khi quét corpus\n\nĐã xử lý '+str(meta['pages'])+' trang và tính '+str(meta['facts'])+' fact ứng viên. Kết quả được lưu trong fact_pop_20261101.csv và đã ghép vào popularity_1000.csv. Phương pháp lọc trước theo đoạn wikitext có thể bỏ sót trường hợp nhãn bị ngắt bởi markup; cách tách câu và alias trùng tên có thể gây sai số. Kết quả là ước lượng trên dump 01/11/2026, không khẳng định fact đúng tại T₁.\n')
 save('complete',str(meta['facts'])+' facts')
except Exception as exc:
 save('failed',repr(exc));raise
