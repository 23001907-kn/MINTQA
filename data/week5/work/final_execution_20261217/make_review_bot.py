from pathlib import Path
p=Path('data/week5/work/continuation_20261216/review_api.py');s=p.read_text(encoding='utf8').replace("root=pathlib.Path('data/week5/work/recovery_20261216/bot_cache')", "root=pathlib.Path('data/week5/work/final_execution_20261217/bot_cache')").replace("data/week5/work/continuation_20261216", "data/week5/work/final_execution_20261217")
Path('data/week5/work/final_execution_20261217/review_bot_api.py').write_text(s,encoding='utf8')
