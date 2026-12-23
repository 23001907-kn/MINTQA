from pathlib import Path
p=Path('data/week5/delivery_current/summary.py');s=p.read_text(encoding='utf8')
s=s.replace('Nguồn   Nhãn         ID       Ngày có trường    Raw  Unique  QID  Event','Nguồn   Nhãn         ID    Raw  Unique  QID  Ngày*  Event')
s=s.replace("f\"• {len(read(WEEK5/'work'/'intensive_20261220'/'dedup_2025_parent_scope.jsonl'))} New cấp tỉnh unique trong phạm vi đã rà; chờ dedup toàn cục.\"", "f\"• {z['scoped_identity']['identity_counts']['both']} fact có 2 đầu theo phạm vi; {z['scoped_identity']['duplicate_groups_merged']} nhóm trùng đã gộp.\",'• 577 tiền thân chỉ có mã cục bộ nghị quyết; chưa unique toàn cục.'")
s=s.replace('• Bảng này không xác nhận đủ bốn sản phẩm cuối hay gate PASS.','• Chưa xác nhận gate PASS hoặc universe hoàn tất.')
p.write_text(s,encoding='utf8')
