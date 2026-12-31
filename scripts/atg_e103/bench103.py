"""Only after independent runs, builds and emission checks finish. Explicit stop on missing results."""
from timing103 import *
import fcntl
def runall():
    with (R/'exclusive-benchmark.lock').open('a')as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        inputs0=['fromzip/ready.json','off/proof.json','rom/measure.csv','segments/test.csv','transferB/decoded.csv','independent/C1_curves.csv','independent/D1_curves.csv']
        inputs0.extend(t+'/native/emission/lowdelay_RaceHorsesC_s224_f3_q37/verified.json' for t in ['D1','C1','D3'])
        inputs0.extend(t+'/decoded.csv' for t in ['E1','E2'])
        for wait in range(600):
            pending=[x for x in inputs0 if not(R/x).is_file()]
            if not pending and not loadcheck():break
            if wait%6==0:print(time.asctime(),'waiting',pending,loadcheck(),flush=True)
            time.sleep(10)
        else:raise TimeoutError('missing prerequisites')
        print(time.asctime(),'quiet',flush=True)
        while float(P('/proc/loadavg').read_text().split()[0])>1.6:time.sleep(10)
        run('matched',2,['Current','W1','C1','C1_0','D1','D2','D3','D4','E1','E2'])
        run('stress',2,['Current','W1','C1','D1','D1_0','D2','D2_0','D3','D3_0','D4','D4_0','E1','E1_0','E2','E2_0'],True)
        import serial103
        serial103.run()
        subprocess.run([sys.executable,T/'reencode103.py'],check=True)
        print('all measurements complete',flush=True)
if __name__=='__main__':runall()

