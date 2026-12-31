from jobs import *
from schedule import clean
dc=home/'HHI/HHI_TS_pred/runs/atg_e4_20261214/session/prefix/bin'
env=dict(PATH='/usr/bin:/bin',USER=os.environ['USER'],HOME=str(home),LANG='C',OMP_NUM_THREADS='1')
def sample(app,trial,reference):
    d=R/trial;d.mkdir(exist_ok=True)
    info=sequence('LB',titles[0]).copy();info.update(start=0,n=3,input=R/'pilot/BaseLB/x.yuv')
    args=buildargs(app,info,32)+['-wdt','128','-hgt','128','--TemporalFilter=0']
    common=['--new-coordinator','--no-gzip','--ckptdir',str(d),'--port-file',str(d/'port')]
    log=(d/'sys.log').open('wb')
    q=subprocess.Popen([dc/'dmtcp_launch',*common,'/bin/bash','-c','exec "$@" >enc.log 2>&1','dq8',*args],cwd=d,stdout=log,stderr=log,env=env)
    time.sleep(2)
    if q.poll()!=None:raise RuntimeError(q.returncode)
    port=(d/'port').read_text().strip()
    def timed():
        z=(P('/proc')/str(q.pid)/'stat').read_text().split()
        return int(z[13])/100,int(z[14])/100
    print('before ckpt',port,timed(),flush=True)
    a=subprocess.run([dc/'dmtcp_command','-p',port,'--bcheckpoint'],cwd=d,env=env,check=True)
    for _ in range(300):
       if list(d.glob('ckpt*.dmtcp'))and (d/'dmtcp_restart_script.sh').exists():break
       time.sleep(.1)
    ck,=list(d.glob('ckpt*.dmtcp'))
    print('checkpoint',ck.stat().st_size,timed(),flush=True)
    time.sleep(.2)
    subprocess.run([dc/'dmtcp_command','-p',port,'--kill'],cwd=d,env=env,check=True);q.wait()
    print('restarting',flush=True)
    q=subprocess.Popen([dc/'dmtcp_restart',*[c for c in common if c!='--no-gzip'],ck],cwd=d,stdout=log,stderr=log,env=env)
    time.sleep(1);print('restarted',q.pid,timed(),flush=True)
    assert q.wait()==0
    log.close()
    for fname in ['stream.bin','rec.yuv']:assert sha(d/fname)==sha(R/'pilot'/reference/fname),fname
    print('PASS',trial,flush=True)
if __name__=='__main__':
 sample(orig/'EncoderApp','trial1','BaseLB')
