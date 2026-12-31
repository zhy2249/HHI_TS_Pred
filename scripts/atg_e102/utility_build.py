from compact import *
for i in range(600):
    if (R/'U2/decoded.csv').exists():break
    time.sleep(1)
else:raise TimeoutError()
for tag,name in [('V1','high'),('V2','full'),('V3','wide')]:
    manufacture(tag,'Useful',name,0)
