import json, shutil
import pytest
import scripts.week5_popularity_11e as e
from tests.test_week5_popularity_11e import setup_dump

def test_transfer_resume_is_reproducible_and_old_run_unchanged(tmp_path, monkeypatch):
    setup_dump(tmp_path, monkeypatch)
    old = tmp_path / 'old'
    initial = e.run(old, 1, False)
    checksum = e.sha(old / 'checkpoint.json')
    new = tmp_path / 'new'
    new.mkdir()
    shutil.copyfile(old / 'checkpoint.json', new / 'checkpoint.json')
    assert json.loads((new / 'checkpoint.json').read_text(encoding='utf8')) == initial
    resumed = e.run(new, 0, True)
    direct = e.run(tmp_path / 'direct', 0, False)
    assert e.sha(old / 'checkpoint.json') == checksum
    for key in ('counts', 'evidence', 'pages_total', 'pages_eligible', 'sentences'):
        assert resumed[key] == direct[key]
    assert set(resumed['counts']) == {'legacy_compatible', 'strict_experimental'}
    assert resumed['counts']['legacy_compatible'] is not resumed['counts']['strict_experimental']

@pytest.mark.parametrize('which', ['sample', 'metadata'])
def test_reject_changed_input_between_chunks(tmp_path, monkeypatch, which):
    setup_dump(tmp_path, monkeypatch)
    sample, metadata = tmp_path / 'sample.jsonl', tmp_path / 'metadata.jsonl'
    shutil.copyfile(e.S, sample)
    shutil.copyfile(e.M, metadata)
    monkeypatch.setattr(e, 'S', sample)
    monkeypatch.setattr(e, 'M', metadata)
    e.run(tmp_path / 'run', 1, False)
    target = sample if which == 'sample' else metadata
    target.write_bytes(target.read_bytes().rstrip() + b' ')
    with pytest.raises(RuntimeError):
        e.run(tmp_path / 'run', 0, True)