from scripts.week5_source1_02a import extract_explicit_whole_list

def test_explicit_mixed_units():
 q = "Sắp xếp toàn bộ diện tích tự nhiên, quy mô dân số của thị trấn Bình Mỹ, xã Đồn Xá và xã La Sơn thành xã mới có tên gọi là xã Bình Mỹ."
 assert [x[0] for x in extract_explicit_whole_list(q)] == ["thị trấn Bình Mỹ", "xã Đồn Xá", "xã La Sơn"]

def test_refuse_partial_and_unconsumed_units():
 for body in ["xã A và một phần diện tích tự nhiên, quy mô dân số của xã B", "xã A, B và xã C", "xã A và xã A", "xã A và phần còn lại của xã B"]:
  assert extract_explicit_whole_list("Sắp xếp toàn bộ diện tích tự nhiên, quy mô dân số của " + body + " thành xã mới có tên gọi là xã C.") is None
