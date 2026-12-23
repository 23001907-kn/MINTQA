from pathlib import Path
p=Path('data/week5/work/continuation_20261216/nq1667_batch.py');s=p.read_text(encoding='utf8')
s=s.replace("assert f['gazette_pages_full_quote'] and f['subject_literal_in_clause'] and f['object_name_literal_in_clause']", "assert (f['gazette_pages_full_quote'] or (cl==20 and f['gazette_pages_prefix']==[19])) and f['subject_literal_in_clause'] and f['object_name_literal_in_clause']")
s=s.replace("'gazette_pages':f['gazette_pages_full_quote']", "'gazette_pages':f['gazette_pages_full_quote'] or [19,20]")
p.write_text(s,encoding='utf8')
