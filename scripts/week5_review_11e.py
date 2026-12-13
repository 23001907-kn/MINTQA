import json,pathlib
P=pathlib.Path('data/week5/runs/prompt11e_20261210');prev=pathlib.Path('data/week5/runs/prompt11d_20261210/lost_review.jsonl');items=[json.loads(s) for s in prev.read_text(encoding='utf8').splitlines()];seven=[x for x in items if x['classification']=='lost_valid_or_sentence_boundary_unresolved']; assert len(seven)==7
out=[]
for x in seven:
 e=x['retrieval'];ss=list(e['legacy_alias_spans'].values());pairs=[(a,b) for a in ss[0] for b in ss[1]];disjoint=[(a,b) for a,b in pairs if a[1]<=b[0] or b[1]<=a[0]];assert pairs and not disjoint and e['clean_similarity']>=.9
 out.append({'fact_id':x['fact_id'],'title':e['title'],'pageid':e['pageid'],'wikitext':e['nearest_wikitext_line'],'clean_sentence':e['nearest_clean_sentence'],'old_sentence':e['old_sentence'],'alias_spans':e['legacy_alias_spans'],'classification':'invalid_match_removed','scope':'strict_experimental','legacy_lexical_result':'valid_match_preserved','reason':'Các span object chỉ nằm trong span subject, không có hai span tách biệt; strict loại đúng theo quy tắc 11C. Lexical legacy vẫn đếm; câu gốc không bị parser xóa. Đây là khác biệt chính sách, không chứng minh lỗi parser.'})
(P/'review_7.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in out),encoding='utf8')
updated=[];mapping={x['fact_id']:x for x in out}
for x in items:updated.append({'fact_id':x['fact_id'],'previous_11d':x['classification'],'evidence':x.get('retrieval'),'update_11e':mapping.get(x['fact_id'],{}).get('classification','insufficient_evidence'),'updated_reason':mapping.get(x['fact_id'],{}).get('reason','Chưa kiểm chứng toàn bộ các match cũ; giữ kết quả 11D và không suy đoán.')})
(P/'review_46.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in updated),encoding='utf8');print('reviewed',len(out),'others preserved',len(updated)-len(out))
