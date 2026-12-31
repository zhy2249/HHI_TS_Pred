"""In-process checkpoints for TQ18 LB and RA only. Re-run on a clean boot."""
from runner import *
import fcntl,shutil,traceback
import long6 as long
from results import certify,report
boot=P('/proc/sys/kernel/random/boot_id').read_text().strip()
dc=P.home()/'HHI/HHI_TS_pred/runs/atg_e4_20261214/session/prefix/bin'
env=dict(PATH='/usr/bin:/bin',USER=os.environ['USER'],HOME=str(P.home()),LANG='C',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',DMTCP_GZIP='0',DMTCP_COORD_HOST='127.0.0.1')
io=threading.Lock();launch=threading.Lock()
def cpu(pid):
 v=(P('/proc')/str(pid)/'stat').read_text().split()
 return (int(v[13])+int(v[14]))/os.sysconf('SC_CLK_TCK')
def persist(p):
 with p.open('rb') as h:os.fsync(h.fileno())
def statline(d,*k):
 print(stamp(),d.parent.name,d.name,*k,flush=True)
def archive(d):
 dst=root/('interrupted2' if not (d/'worker.json').exists() else 'abandoned/'+load(d/'worker.json')['boot'])/d.parent.name/d.name
 dst.parent.mkdir(parents=True,exist_ok=True)
 assert not dst.exists()
 if (d/'worker.json').exists():assert load(d/'worker.json')['boot']!=boot
 else:assert load(d/'enc.log.pid.json')['started'] < time.time()-float(P('/proc/uptime').read_text().split()[0])
 assert not(d/'ok.json').exists() and not(d/'enc.log.time.json').exists()
 d.rename(dst)
def encode(d,u):
    pins=u['core'];ck=d/'checkpoint';ck.mkdir(exist_ok=True);mp=d/'snapshot.json'
    v=load(mp)if mp.is_file() else dict(segments=0,raw=0.0,over=0.0,wall=0.0,iteration=0,first=time.time())
    seg=v['segments']+1
    card=d/('port.'+boot+'.'+str(seg))
    common=['--new-coordinator','--ckptdir',str(ck),'--port-file',str(card)]
    if seg==1:
        cmd=[dc/'dmtcp_launch','--no-gzip',*common,'/bin/bash','-c','exec "$@" >enc.log 2>&1','tq18',*u['cmd']]
    else:
        img=ck/v['image'];assert img.stat().st_size==v['size'] and v['boot']!=boot
        for name,nbytes in v['sizes'].items():
            f=d/name;assert f.stat().st_size>=nbytes
            # Keep bytes written since the snapshot separate. DMTCP restores fd offsets.
            if f.stat().st_size!=nbytes:
                with f.open('r+b')as h:
                    h.seek(nbytes);(d/(name+'.after.'+load(d/'worker.json')['boot'])).write_bytes(h.read());h.truncate(nbytes)
            assert sha(f)==v['sums'][name]
        cmd=[dc/'dmtcp_restart',*common,img]
    with (d/'checkpoint.log').open('ab')as outlog:
        with launch:
            ts=time.time()
            proc=subprocess.Popen(['taskset','-c',str(pins),*cmd],cwd=d,env=env,stdout=outlog,stderr=outlog)
            put(d/'worker.json',dict(boot=boot,pid=proc.pid,segment=seg,core=pins,started=ts))
            time.sleep(.35)
        statline(d,'begin',seg,'from',v['iteration'],round(v['raw'],1))
        it=v['iteration'];over=v['over']
        nxt=ts+((88+10*pins)if seg==1 else (45+3*pins))
        while True:
            pid,status,ru=os.wait4(proc.pid,os.WNOHANG)
            if pid:
                proc.returncode=os.waitstatus_to_exitcode(status)
                if proc.returncode:raise RuntimeError((d,proc.returncode,(d/'checkpoint.log').read_text()[-300:]))
                break
            if time.time()<nxt:time.sleep(2);continue
            with io:
                if not card.exists():raise RuntimeError('No checkpoint port')
                port=card.read_text().strip();assert port.isdigit()
                if seg==1 and not (d/'enc.log').exists():nxt=time.time()+30;continue
                a=cpu(proc.pid);t=time.time()
                sub=subprocess.run([dc/'dmtcp_command','-p',port,'--bcheckpoint'],cwd=d,stdout=outlog,stderr=outlog,env=env,timeout=120)
                if sub.returncode:
                    statline(d,'defer',sub.returncode);nxt=time.time()+30;continue
                for _ in range(800):
                    files=list(ck.glob('ckpt_*.dmtcp'))
                    if files and not list(ck.glob('*.dmtcp.temp')):break
                    time.sleep(.1)
                img,=files
                b=cpu(proc.pid);size=img.stat().st_size;assert size>1000000
                persist(img)
                paths=['enc.log','stream.bin','enc.yuv']
                for nm in paths:persist(d/nm)
                it+=1;slot=ck/f'save{it%2}.dmtcp'
                img.replace(slot)
                value=dict(segments=seg,raw=v['raw']+a,over=over,wall=v['wall']+t-ts,first=v['first'],iteration=it,size=size,image=slot.name,boot=boot,
                   sizes={p:(d/p).stat().st_size for p in paths},sums={p:sha(d/p)for p in paths},frames=len(encframes((d/'enc.log').read_text(errors='replace'))),date=stamp())
                put(mp,value);persist(mp)
                old=ck/f'save{(it+1)%2}.dmtcp'
                if old.exists():old.unlink()
                over+=max(0,b-a)
                statline(d,'saved',it,value['frames'],size,round(time.time()-t,1))
                nxt=time.time()+(210 if it<=6 else 400)
    raw=v['raw']+ru.ru_utime+ru.ru_stime
    meta=dict(status=0,cpu=raw,peak=ru.ru_maxrss,wall=v['wall']+time.time()-ts,excl=raw-over,over=over,resumptions=seg-1,count=it,first=v['first'],finish=time.time())
    assert (d/'stream.bin').is_file() and 'Total Time:' in (d/'enc.log').read_text(errors='replace')
    put(d/'enc.log.time.json',meta);persist(d/'enc.log.time.json')
    statline(d,'encoded',seg,it,round(raw,2),round(over,2))
def check_old(d):
    a=encframes((d/'enc.log').read_text(errors='replace'));keys=('poc','frame','qp','bits','y','u','v','md5')
    for name in ['interrupted','interrupted2']:
        f=root/name/d.parent.name/d.name/'enc.log'
        if f.exists():
            b=encframes(f.read_text(errors='replace'))
            assert len(a)>=len(b)and all(all(p[k]==q[k] for k in keys) for p,q in zip(a,b)),(d,name)
def protect(m,c,t,q,core):
 d,u=makejob(m,c,t,q,core)
 if (d/'ok.json').is_file():
    z=certify(d);assert u==load(d/'plan.json')
    return z
 if (d/'plan.json').is_file():assert u==load(d/'plan.json')
 if (d/'enc.log').exists()and not(d/'enc.log.time.json').exists()and not (d/'snapshot.json').exists():archive(d)
 d.mkdir(exist_ok=True,parents=True)
 if not(d/'plan.json').exists():put(d/'plan.json',u)
 if not(d/'enc.log.time.json').is_file():encode(d,u)
 check_old(d)
 if not (d/'dec.log.time.json').is_file():
    if (d/'dec.log').exists():(d/'dec.log').rename(d/('interrupted.dec.'+boot))
    run(u['decode'],core,d,'dec.log')
 z=verify(d,u);certify(d)
 statline(d,'verified',round(z['cpu'],2))
 for img in (d/'checkpoint').glob('save?.dmtcp'):img.unlink()
 return z
def main():
 with (root/'controller.lock').open('a')as l:
    fcntl.flock(l,fcntl.LOCK_EX|fcntl.LOCK_NB)
    assert dc.is_dir()
    for p in out.glob('*/AI_*'):certify(p)
    assert len(list(out.glob('*/AI_*/ok.json')))==24
    assert not list(out.glob('*/*/failed.json'))
    print(stamp(),boot,flush=True)
    long.point=protect
    sys.argv=['long.py','run']
    long.main()
    report(strict=True)
    subprocess.run([sys.executable,'-u',str(root/'lab/bench.py')],check=True)
if __name__=='__main__':main()
