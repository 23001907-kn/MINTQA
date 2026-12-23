import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path.cwd()))
from src.week5_popularity_11c import clean
root = pathlib.Path('data/week5')
rows = [json.loads(line) for line in (root / 'delivery_current/popularity_results.jsonl').read_text(encoding='utf8').splitlines()]
unknown = {r['subject_qid'] for r in rows if r.get('bot_stub') == 'unknown'}
found = {}
for directory in ('task3_t1_bot_individual_20261213', 'task3_bot_execution_20261214', 'task3_bot_batch_20261213', 'task3_t1_bot_20261213'):
    for path in (root / 'work' / directory).glob('*.json'):
        try:
            data = json.loads(path.read_text(encoding='utf8'))
            if data.get('status') != 200: continue
            pages = data['response']['query']['pages']
            for subject in data.get('subjects', []):
                qid = subject.get('qid')
                if qid not in unknown: continue
                matches = [p for p in pages if p.get('title') == subject.get('title') and p.get('ns') == 0]
                if len(matches) != 1 or not matches[0].get('revisions'): continue
                page = matches[0]; rev = page['revisions'][0]
                if rev['timestamp'] > '2024-12-31T16:59:59Z': continue
                prose, _ = clean(rev['slots']['main']['content'])
                length = sum(len(line.strip()) for line in prose.splitlines() if len(line.strip()) >= 50)
                if length >= 1500:
                    found[qid] = {'conservative_cleaned_length': length, 'revision_id': rev['revid'], 'timestamp': rev['timestamp'], 'pageid': page['pageid'], 'url': data.get('url'), 'raw_response': str(path)}
        except (ValueError, KeyError, TypeError, AttributeError): continue
print(json.dumps(found, ensure_ascii=False, indent=2))
