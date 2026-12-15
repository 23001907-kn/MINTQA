import json,pathlib
O=pathlib.Path('data/week5/final_delivery');q=json.loads((O/'question_bank_inventory.json').read_text(encoding='utf8'))
rows=[
 {'criterion':'VI-POP questions','requirement':'target ~800, minimum 600','actual':None,'status':'NOT_MEASURABLE','gap':None,'reason':'24 draft questions not mapped and verified as VI-POP'},
 {'criterion':'VI-POP P17/P27/P495','requirement':'<=20% of benchmark facts','actual':None,'status':'NOT_MEASURABLE','gap':None,'reason':'research sample 200/1000 is not benchmark'},
 {'criterion':'VI-POP bot_stub per type','requirement':'<=10% entities per type','actual':None,'status':'NOT_MEASURABLE','gap':None,'reason':'all bot_stub labels unknown'},
 {'criterion':'VI-TI questions','requirement':'target ~500, minimum 300','actual':None,'status':'NOT_MEASURABLE','gap':None,'reason':'draft questions not mapped to VI-TI'},
 {'criterion':'VI-TI one N hop','requirement':'>=50% questions','actual':None,'status':'NOT_MEASURABLE','gap':None,'reason':'benchmark question hop labels unavailable'},
 {'criterion':'VI-TI verified New','requirement':'>=150 distinct verified New facts','actual':None,'status':'NOT_MEASURABLE','gap':None,'reason':'0 PASS among 77 sampled; full universe not validated'},
 {'criterion':'VI-TI administrative share','requirement':'<=60% New facts','actual':None,'status':'NOT_MEASURABLE','gap':None,'reason':'benchmark fact set and verification not established'},
 {'criterion':'VI-UPD questions','requirement':'target ~300, minimum 200','actual':None,'status':'NOT_MEASURABLE','gap':None,'reason':'draft questions not mapped to VI-UPD'},
 {'criterion':'VI-UPD exactly one U hop','requirement':'every question','actual':None,'status':'NOT_MEASURABLE','gap':None,'reason':'benchmark question hop labels unavailable'},
 {'criterion':'VI-UPD distinct Updated','requirement':'>=150 distinct verified Updated facts','actual':None,'status':'NOT_MEASURABLE','gap':None,'reason':'4 provisional unique Updated candidates; validation incomplete'},
 {'criterion':'VI-UPD administrative','requirement':'>=30%','actual':None,'status':'NOT_MEASURABLE','gap':None,'reason':'verified benchmark facts unavailable'},
 {'criterion':'VI-UPD personnel','requirement':'>=30%','actual':None,'status':'NOT_MEASURABLE','gap':None,'reason':'verified benchmark facts unavailable'}]
(O/'benchmark_gaps.json').write_text(json.dumps({'question_bank':q,'criteria':rows},ensure_ascii=False,indent=2),encoding='utf8')