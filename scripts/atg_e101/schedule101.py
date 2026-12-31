from timing101 import *
tag,after=sys.argv[1:3]
for _ in range(800):
    if (R/tag/'decoded.csv').exists() and (R/after/'clock_ce/means.csv').exists():break
    time.sleep(3)
else:raise TimeoutError((tag,after))
clock(tag,'ce',2,4)
