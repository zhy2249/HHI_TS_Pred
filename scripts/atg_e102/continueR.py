from compact import *
if not (R/'R2/decoded.csv').exists():
    validate('R2',False,workers=3)
manufacture('R3','Gate','linked7',0)
