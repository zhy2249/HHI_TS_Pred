"""Start only after the main timing, its equivalent controls and the independent ZIP recheck."""
from special102 import *
import fcntl
def defer():
    target=['fromzip/reencode.json','timing/matched/totals.csv','timing/stress/totals.csv','serial/check.csv']
    for i in range(500):
        if all((R/p).exists() for p in target):break
        if i%12==0:print(time.asctime(),'waiting for paired timing/encoders',flush=True)
        time.sleep(10)
    assert all((R/p).is_file() for p in target)
    with (R/'exclusive-benchmark.lock').open('a')as f:
        fcntl.flock(f,fcntl.LOCK_EX)
        assert len(rows(R/'serial/check.csv'))==16
        go()
if __name__=='__main__':defer()
