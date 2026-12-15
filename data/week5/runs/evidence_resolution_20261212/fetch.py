import requests,hashlib,json,pathlib,time,datetime
P=pathlib.Path('data/week5/runs/evidence_resolution_20261212')
items=[
('qn_chair_t1.html','https://quangninh.gov.vn/chuyen-de/hotroDNNVV/Trang/ChiTietTinTuc.aspx?nid=149006'),
('qn_chair_t2.html','https://quangninh.gov.vn/chuyen-de/mttqvoicutri/Trang/ChiTietTinTuc.aspx?nid=161659'),
('qn_secretary_t2.html','https://www.quangninh.gov.vn/Trang/ChiTietTinTuc.aspx?nid=161673'),
('cb_chair_t2.html','https://quochoi.vn/pages/tim-kiem.aspx?ItemID=97758'),
('foreign_t1.html','https://mofahcm.gov.vn/tin-tuc/hoat-dong-doi-ngoai-cua-viet-nam/pho-thu-tuong-bo-truong-ngoai-giao-bui-thanh-son-vieng-va-ghi-so-tang-chia-buon-tai-dai-su-quan-han-quoc'),
('foreign_appointment.html','https://xaydungchinhsach.chinhphu.vn/thu-tuong-trao-quyet-dinh-bo-nhiem-2-pho-thu-tuong-3-bo-truong-119251025121401334.htm'),
('cb_decisions.html','https://xaydungchinhsach.chinhphu.vn/danh-sach-chu-tich-pho-chu-tich-ubnd-cac-tinh-thanh-pho-moi-sau-sap-xep-sap-nhap-11925062507103735.htm'),
('f1_results.html','https://www.formula1.com/en/results/2025/races/1256/japan/race-result')]
s=requests.Session();s.headers['User-Agent']='MINTQA-VI/1.0 academic research; evidence verification';logpath=P/'fetch_log.json'
log=json.loads(logpath.read_text(encoding='utf8')) if logpath.exists() else []
done={x['url'] for x in log if x.get('status')==200 and x.get('file')}
for name,url in items:
 if url in done:continue
 try:
  r=s.get(url,timeout=15);z={'url':url,'status':r.status_code,'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'retry_after':r.headers.get('Retry-After')}
  if r.ok:
   f=P/name;f.write_bytes(r.content);z.update(file=str(f),sha256=hashlib.sha256(r.content).hexdigest(),size=len(r.content))
  log.append(z);logpath.write_text(json.dumps(log,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
  if r.status_code==429:break
 except requests.RequestException as e:
  log.append({'url':url,'error':str(e),'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()});logpath.write_text(json.dumps(log,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
 time.sleep(1)
print([(x.get('status'),x.get('file'),x.get('error')) for x in log])
