import pytest
from scripts.week5_source1_02a import extract_collective_whole

def test_whole_collective_with_context():
 q='Sắp xếp toàn bộ diện tích tự nhiên, quy mô dân số của các xã An A (huyện B), An C và An D thành xã mới có tên gọi là xã An E.'
 assert [x[:2] for x in extract_collective_whole(q)] == [('xã An A (huyện B)','toàn bộ'),('xã An C','toàn bộ'),('xã An D','toàn bộ')]

def test_refuse_partial_remainder_and_extra_prefix():
 q='Sắp xếp toàn bộ diện tích tự nhiên, quy mô dân số của các xã An A, An B và An C thành xã mới có tên gọi là xã An E.'
 assert extract_collective_whole(q.replace('An B','một phần diện tích tự nhiên của An B')) is None
 assert extract_collective_whole(q.replace('An B','phần còn lại của An B')) is None
 assert extract_collective_whole(q.replace('An B','xã An B')) is None
