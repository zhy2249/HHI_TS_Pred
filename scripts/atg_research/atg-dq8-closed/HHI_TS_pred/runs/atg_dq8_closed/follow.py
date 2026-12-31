from metrics import *
import traceback,fcntl
lock=(R/'follow.lock').open('a')
fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)

def flushpath(file):
 with open(file,'rb') as fh:os.fsync(fh.fileno())

def report(*a):
 print(time.strftime('%F %T',time.gmtime()),*a,flush=True)
 try:os.fsync(sys.stdout.fileno())
 except OSError:pass

if '--after' in sys.argv:
 while b'failure' not in (R/'verify.log').read_bytes() and len(list(work.glob('*/*/verify.json')))<32:time.sleep(10)
done=set()
while True:
 for s,j in itertools.product(('Current','DQ8'),jobs):
    k=key(j);p=work/s/k
    if (s,k)in done or not(p/'done.json').exists():continue
    try:
        result=verify(j,s)
        assert result and result['md5ok']==result['frames']
        for nm in ('dec.yuv','dec.log','verify.json','frames.csv'):flushpath(p/nm)
        report('verified',s,k,result['frames'],round(result['cpu'],2),round(result['kbps'],3))
        done.add((s,k))
    except Exception as e:
        traceback.print_exc()
        report('failure',s,k,repr(e))
        raise
 if len(done)==32:break
 time.sleep(15)
from reportset import report as tabulate
tabulate(True)
report('All curves ready')
