from core102 import *
import fcntl
def run(name,*args):
    print(time.asctime(),name,flush=True)
    subprocess.run([sys.executable,'-B',T/name,*args],env=dict(clean(),RAYON_NUM_THREADS='1'),check=True)
def work():
    for i in range(200):
        if (R/'timing/specialized/totals.csv').exists():break
        if i%12==0:print(time.asctime(),'holding until specialized clock finishes',flush=True)
        time.sleep(10)
    assert len(rows(R/'timing/specialized/clock.csv'))==224
    with (R/'exclusive-benchmark.lock').open('a')as f:
        fcntl.flock(f,fcntl.LOCK_EX)
        if not (R/'W2/restored.json').is_file():
            run('auditW2.py')
            write(R/'W2/restored.json',json.dumps(dict(sha256=sha(W/'source/Lib/CommonLib/E102Engine.cpp'))))
        for k in ['final102','timepaper102','delivery102','index102','render102']:
            run(k+'.py')
        sync();print('ready for PDF audit')
if __name__=='__main__':work()
