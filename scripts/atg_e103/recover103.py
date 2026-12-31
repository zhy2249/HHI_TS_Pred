from native103 import *
if not (R/'D4/decoded.csv').is_file():
    validate('D4',False,workers=3)
assert len(rows(R/'D4/decoded.csv'))==48
