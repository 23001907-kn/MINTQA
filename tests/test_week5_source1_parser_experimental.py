from scripts.week5_source1_parser_experimental import parse

def test_qualifier_and_area_scope_are_preserved():
    q = ('Sắp xếp toàn bộ diện tích tự nhiên, quy mô dân số của phường 5 (thành phố Cà Mau), '
         'một phần diện tích tự nhiên của xã Bình An thành phường mới có tên gọi là phường An Hòa.')
    result = parse(q)
    assert result[0]['object'] == 'phường 5 (thành phố Cà Mau)'
    assert result[0]['explicit_locality_qualifier'] is True
    assert result[0]['scope_basis'] == 'area_and_population'
    assert result[1]['scope'] == 'partial'
    assert result[1]['scope_basis'] == 'area_only'
    assert result[1]['identity_status'] == 'requires_independent_identification'

def test_does_not_invent_district_from_neighbor():
    q = ('Sắp xếp toàn bộ diện tích tự nhiên, quy mô dân số của Phường 7 (thành phố Cà Mau), '
         'Phường 6 thành phường mới có tên gọi là phường Hòa Thành.')
    result = parse(q)
    assert result[1]['object'] == 'phường 6'
    assert result[1]['explicit_locality_qualifier'] is False
    assert result[1]['identity_status'] == 'requires_independent_identification'
def test_joined_conjunction_does_not_merge_entities_or_inherit_wrong_type():
    q = ('Sắp xếp toàn bộ diện tích tự nhiên, quy mô dân số của thị trấn Châu Thành '
         '(huyện Châu Thành, tỉnh Bến Tre) vàcác xã Tân Thạch, Tường Đa, Phú Túc '
         'thành xã mới có tên gọi là xã Phú Túc.')
    assert [x['object'] for x in parse(q)] == [
        'thị trấn Châu Thành (huyện Châu Thành, tỉnh Bến Tre)', 'xã Tân Thạch',
        'xã Tường Đa', 'xã Phú Túc']