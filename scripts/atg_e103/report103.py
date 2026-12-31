from core103 import *
import fcntl
def script(name,*args):
    print(time.asctime(),name,flush=True)
    subprocess.run([sys.executable,'-B',T/(name+'.py'),*args],env=dict(clean(),RAYON_NUM_THREADS='1'),check=True)
def finalize():
    req=['releases.csv','catalog.json','restored.json','F1_sw.csv','enc.csv','time.csv']
    for n in range(480):
        if all((fin/f).exists()for f in req)and len(rows(fin/'clock.csv'))==1000:break
        if not n%18:print(time.asctime(),'waiting for post103 outputs',flush=True)
        time.sleep(10)
    assert all((fin/f).exists()for f in req)
    with (R/'exclusive-benchmark.lock').open('a')as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        for name in ['timepaper103','delivery103','index103','render103']:script(name)
        sync();print('ready to inspect')
if __name__=='__main__':finalize()
