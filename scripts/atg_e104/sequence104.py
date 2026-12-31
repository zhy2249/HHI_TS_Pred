"""Benchmark only after all competing codec jobs have left the CPU."""
from timing104 import *
import fcntl,serial104
q=['Current','W1','E2','K2','L1','L3','M1','M2','M4','L1_0']
def wait(req):
    for i in range(3600):
        pending=[k for k in req if not(R/k).is_file()]
        if not pending:return
        if not i%60:print(time.asctime(),'waiting for',*pending,flush=True)
        time.sleep(3)
    raise RuntimeError(pending)
def narrow():
    wait(['M4/decoded.csv','off/proof.json'])
    if not (R/'segments/test.csv').is_file():
        subprocess.run([sys.executable,T/'segment104.py','L1','K2','M1','M2','M4'],check=True)
    print('boundary cases ready',flush=True)
def execute():
    narrow()
    wait(['independent/L1_curves.csv','price/J1R3-main.curves.csv','cross/decoded.csv','transferB/decoded.csv','rom/measure.csv'])
    while loadcheck() or float(P('/proc/loadavg').read_text().split()[0])>1.65:time.sleep(6)
    print('isolated benchmarks',time.asctime(),flush=True)
    run('main',2,q)
    serial104.run()
    run('pressure',2,['Current','K2','L1','L2','L3','L4','M1','M2','M3','M4'],True)
    sync()
if __name__=='__main__':
    with (R/'clock.lock').open('a')as f:
        fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        execute()
