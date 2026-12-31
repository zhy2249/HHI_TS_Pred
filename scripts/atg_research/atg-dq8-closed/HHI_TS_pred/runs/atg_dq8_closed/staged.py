from jobs import *
import threading,fcntl,shutil,traceback
from checkpoint_try import dc,env
from schedule import clean
from concurrent.futures import ThreadPoolExecutor,as_completed
env.update(DMTCP_GZIP='0',DMTCP_COORD_HOST='127.0.0.1')
boot=P('/proc/sys/kernel/random/boot_id').read_text().strip()
lock=threading.Lock()
jump=threading.Lock()
runtime=R/'round'
def sync(f):
    with f.open('rb') as q:
        os.fsync(q.fileno())
        if f.suffix=='.dmtcp':os.posix_fadvise(q.fileno(),0,0,os.POSIX_FADV_DONTNEED)
def write(file,d):
    a=file.with_suffix('.tmpfile');a.write_text(json.dumps(d,indent=1))
    sync(a);a.replace(file)
def utc():return time.strftime('%Y-%m-%d %H:%M:%S',time.gmtime())
def log(*a):
    print(utc(),*a,flush=True)
    if sys.stdout.isatty()==False:
        try:os.fsync(sys.stdout.fileno())
        except OSError:pass
def cpu(pid):
    z=(P('/proc')/str(pid)/'stat').read_text().split()
    return tuple(int(z[i])/os.sysconf('SC_CLK_TCK') for i in [13,14])
def complete(path,k,side,info,logfile,countSeg,elapsed,us,sy,xu,xs,peak,stamps,start,old=0):
    for nm in ['enc.log','rec.yuv','stream.bin']:sync(path/nm)
    txt=logfile.read_text(errors='replace')
    assert 'Total Time:'in txt and 'SignPred:4'in txt and 'TS_FIXED_PREDICTOR=current'in txt
    checks=re.findall(r'\[MD5:([0-9a-f,]+)\]',txt)
    assert len(checks)==info['n'] and (path/'rec.yuv').stat().st_size==info['w']*info['h']*3*info['n']
    h=sha(path/'stream.bin')
    t=float(re.search(r'Total Time:\s*([\d.]+) sec',txt)[1])
    a=dict(start=start,end=start+elapsed,realEnd=time.time(),segments=countSeg,app_time=t,cpu=us+sy-xu-xs,user=us,sys=sy,peak=peak,ckUser=xu,ckSys=xs,checkpoints=stamps,md5=checks,hash=h,rec=sha(path/'rec.yuv'),log=sha(logfile))
    if side=='Current'and k.startswith('LB_'):a['history_match']=cat[k]['sha256']==h
    assert a['cpu']>0
    write(path/'done.json',a)
    log('DONE',side,k,round(a['cpu'],3),countSeg,stamps,round(xu+xs,3),a.get('history_match'))
def run(idx,side,core,interval):
    job=jobs[idx];k=key(job);u,t,n=job
    app=(orig if side=='Current'else clean/'bin/release')/'EncoderApp'
    info=sequence(u,t);args=buildargs(app,info,n)
    ids=jsonfile(R/'frozen.json')
    assert sha(app)==ids['originalEncoder'if side=='Current'else'test']
    path=runtime/side/k;path.mkdir(parents=True,exist_ok=True)
    snaps=path/'checkpoint';snaps.mkdir(exist_ok=True)
    meta=path/'plan.json'
    identity=dict(case=k,side=side,qp=n,core=core,app=sha(app),cmd=args,**info)
    if meta.exists():
        old=jsonfile(meta);core=old['core'];identity['core']=core;assert old==identity
    else:write(meta,identity)
    if (path/'done.json').exists():
        check=jsonfile(path/'done.json');assert check['hash']==sha(path/'stream.bin')and check['rec']==sha(path/'rec.yuv')
        return
    hold=(path/'worker.lock').open('a');fcntl.flock(hold,fcntl.LOCK_EX|fcntl.LOCK_NB)
    step=path/'progress.json'
    envp=dict(env)
    sf=path/'sys.log';lf=path/'enc.log'
    countSeg=0;elapsed=0.;us=sy=xu=xs=0.;peak=0;stamps=0
    start=time.time()
    if step.exists():
        v=jsonfile(step);countSeg=v['segments'];elapsed=v['elapsed'];us=v['user'];sy=v['sys'];xu=v['ckUser'];xs=v['ckSys'];peak=v['peak'];stamps=v['checkpoints'];start=v['start']
        ck=snaps/v['image'];assert ck.stat().st_size==v['length']
    for f in [*snaps.glob('*.dmtcp.temp'),*snaps.glob('ckpt_*.dmtcp')]:
        f.rename(f.with_suffix('.aborted'+str(time.time_ns())))
    if countSeg>0:
        with ck.open('rb')as fh:
            os.posix_fadvise(fh.fileno(),0,0,os.POSIX_FADV_SEQUENTIAL)
    countSeg+=1
    common=['--new-coordinator','--ckptdir',str(snaps),'--port-file',str(path/('port'+str(countSeg)))]
    portfile=P(common[-1])
    command=[dc/'dmtcp_restart',*common,ck] if countSeg>1 else [dc/'dmtcp_launch','--no-gzip',*common,'/bin/bash','-c','exec "$@" >enc.log 2>&1','dq8',*args]
    with sf.open('ab') as output:
        ts=time.time()
        with jump:
            p=subprocess.Popen(['taskset','-c',str(core),*command],cwd=path,stdout=output,stderr=output,env=envp)
            time.sleep(.65)
            if countSeg>1:
                with ck.open('rb')as fh:os.posix_fadvise(fh.fileno(),0,0,os.POSIX_FADV_DONTNEED)
        write(path/'run.json',dict(pid=p.pid,started=ts,core=core,boot=boot,segment=countSeg))
        log('BEGIN'if countSeg==1 else'RESUME',side,k,core,'segment',countSeg,round(us+sy,1))
        nxt=ts+98+5*core
        while True:
            pid,status,ru=os.wait4(p.pid,os.WNOHANG)
            if pid:
                p.returncode=os.waitstatus_to_exitcode(status)
                if p.returncode!=0:raise RuntimeError((k,side,p.returncode,str(sf)))
                break
            if time.time()<nxt:time.sleep(2);continue
            with lock:
                u0,s0=cpu(p.pid)
                if not portfile.exists():raise RuntimeError('missing port '+str(path))
                port=portfile.read_text().strip();assert port.isdigit()
                task=time.time()
                ret=subprocess.run([dc/'dmtcp_command','-p',port,'--bcheckpoint'],cwd=path,env=envp,stdout=output,stderr=output,timeout=180)
                if ret.returncode:
                    nxt=time.time()+20;log('check deferred',k,ret.returncode);continue
                for _ in range(1500):
                    good=list(snaps.glob('ckpt_*.dmtcp'))
                    if good and not list(snaps.glob('*.dmtcp.temp')):break
                    time.sleep(.1)
                if not good:raise RuntimeError('missing checkpoint image '+str(path))
                assert len(good)==1,good
                img=good[0];u1,s1=cpu(p.pid)
                length=img.stat().st_size
                assert length>1000000
                xu+=max(0,u1-u0);xs+=max(0,s1-s0)
                sync(img)
                for f in ['rec.yuv','stream.bin','enc.log']:sync(path/f)
                stamps+=1;final=snaps/('keep%d.dmtcp'%(stamps%2));img.replace(final)
                value=dict(start=start,segments=countSeg,elapsed=elapsed+task-ts,user=us+u0,sys=sy+s0,ckUser=xu-(u1-u0),ckSys=xs-(s1-s0),checkpoints=stamps,peak=peak,image=final.name,length=length,boot=boot,utc=utc())
                write(step,value)
                log('SAVED',side,k,stamps,round(us+u0+sy+s0),length,round(time.time()-task,2),lf.read_bytes().count(b'POC '))
                nxt=time.time()+interval
    complete(path,k,side,info,lf,countSeg,elapsed+time.time()-ts,us+ru.ru_utime,sy+ru.ru_stime,xu,xs,max(peak,ru.ru_maxrss),stamps,start)
def queue():
    # Pair the heaviest points on sibling processors. Opposite sides lead on alternating pairs.
    lanejobs=[(j,'DQ8'if (i+j)%2==0 else'Current')for j in range(16) for i in range(2)]
    tasks=[];busy=set()
    for j,side in lanejobs:
        p=runtime/side/key(jobs[j])
        if (p/'done.json').exists():continue
        if (p/'plan.json').exists():
            c=jsonfile(p/'plan.json')['core']
            if (p/'run.json').exists():
                r=jsonfile(p/'run.json')
                if r['boot']==boot and (P('/proc')/str(r['pid'])/'cmdline').exists():
                    busy.add(c//2*2);continue
            tasks.append((j,side,c))
        else:tasks.append((j,side,None))
    def worker(c):
        while True:
            with fetch:
                if (R/'STOP').exists():return
                pos=next((i for i,x in enumerate(tasks)if x[2] is not None and x[2]//2==c//2),None)
                if pos is None:pos=next((i for i,x in enumerate(tasks)if x[2] is None),None)
                if pos is None:return
                j,side,_=tasks.pop(pos)
            try:run(j,side,c,360)
            except Exception as e:
                traceback.print_exc();log('FAIL',j,side,c,e);return
    fetch=threading.Lock()
    with ThreadPoolExecutor(12)as ex:
        futures=[]
        for core in [0,2,4,6,8,10]:
            if core not in busy:futures.append(ex.submit(worker,core))
            time.sleep(.45)
        for f in as_completed(futures):f.result()
if __name__=='__main__':queue()
