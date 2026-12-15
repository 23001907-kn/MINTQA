from pathlib import Path
s=Path('data/week5/work/task13_execution_20261214/bot_fetch.py').read_text(encoding='utf8')
s=s.replace("out=root/'task3_bot_execution_20261214'", "out=root/'task3_bot_closure_20261214'")
s=s.replace("'task3_bot_batch_20261213'):","'task3_bot_batch_20261213','task3_bot_execution_20261214'):")
Path('data/week5/work/task13_closure_20261214/bot_fetch.py').write_text(s,encoding='utf8')
s=Path('data/week5/work/task13_execution_20261214/bot_review.py').read_text(encoding='utf8').replace("task3_bot_execution_20261214'", "task3_bot_closure_20261214'")
Path('data/week5/work/task13_closure_20261214/bot_review.py').write_text(s,encoding='utf8')
