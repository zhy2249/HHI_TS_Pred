from timing import *
for _ in range(400):
    if (R/'U3/smoke.csv').exists():break
    time.sleep(2)
clock('U3','ce',2,4)
