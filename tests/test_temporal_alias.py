from src.normalize import vietnamese_aliases
from src.temporal import classify


def test_aliases_and_temporal_policy():
    aliases={'vi':[{'language':'vi','value':'  Ha\u0300  No\u0323\u0302i '},{'language':'vi','value':'Hà Nội'}, {'language':'en','value':'Hanoi'}]}
    assert vietnamese_aliases(aliases)==['Hà Nội']
    assert classify('P150',{}) == 'unknown_temporal_context'
    assert classify('P150',{'P580':[]}) == 'qualified_temporal_review'
    assert classify('P569',{}) == 'potential_conflict_review'
    assert classify('P99999',{}) == 'unsupported'
