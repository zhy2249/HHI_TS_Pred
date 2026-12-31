from timing101 import *
tag=sys.argv[1]
for _ in range(450):
    if (R/tag/'smoke.csv').exists():break
    time.sleep(3)
assert (R/tag/'smoke.csv').exists()
clock(tag,'ce',2,4)

