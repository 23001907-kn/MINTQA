from pathlib import Path
p=Path('data/week5/work/task3_bot_batch_review_20261213.py');s=p.read_text(encoding='utf8').replace("task3_bot_batch_20261213'", "task3_bot_execution_20261214'")
Path('data/week5/work/task13_execution_20261214/bot_review.py').write_text(s,encoding='utf8')
