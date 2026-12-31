"""Only after independent runs, builds and emission checks finish. Explicit stop on missing results."""
from timing102 import *
import fcntl
def runall():
    with (R/'exclusive-benchmark.lock').open('a')as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        inputs0=['fromzip/ready.json','off/proof.json','rom/measure.csv','segments/test.csv','transferB/decoded.csv','independent/P2_curves.csv','independent/W1_curves.csv']
        inputs0.extend(t+'/native/emission/lowdelay_RaceHorsesC_s224_f3_q37/verified.json' for t in ['W1','V2','U1'])
        for wait in range(600):
            pending=[x for x in inputs0 if not(R/x).is_file()]
            if not pending and not loadcheck():break
            if wait%6==0:print(time.asctime(),'waiting',pending,loadcheck(),flush=True)
            time.sleep(10)
        else:raise TimeoutError('missing prerequisites')
        print(time.asctime(),'quiet',flush=True)
        while float(P('/proc/loadavg').read_text().split()[0])>1.6:time.sleep(10)
        run('matched',2,['Current','W1','W1_0','U1','U2','E101','V3','V2'])
        run('stress',2,['Current','W1','U1','U1_0','U2','U2_0','V3','V3_0','V2','V2_0','P2','P2_0'],True)
        import serial102
        serial102.run()
        subprocess.run([sys.executable,T/'reencode102.py'],check=True)
        print('all measurements complete',flush=True)
if __name__=='__main__':runall()
