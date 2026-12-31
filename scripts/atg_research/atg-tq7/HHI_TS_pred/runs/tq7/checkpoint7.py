"""Optional per-run local checkpoints. Plain subprocess without TQ7_CKPT."""
import threading
serial=threading.Lock()
import os,subprocess,hashlib,json,time
from pathlib import Path
def encode_at(d,argv,env):
 d=Path(d)
 def flush(names):
    for name in names:
        if name.exists():
            with name.open('rb')as fp:os.fsync(fp.fileno())
 meta=d/'encoded.json'
 plan=dict(argv=list(map(str,argv)),sha=hashlib.sha256(Path(argv[0]).read_bytes()).hexdigest())
 if meta.exists():
    assert json.loads(meta.read_text())==plan and (d/'loop.bin').stat().st_size>0
    return
 if not os.getenv('TQ7_CKPT'):
    with (d/'enc.log').open('wb')as fp:subprocess.run(argv,cwd=d,env=env,stdout=fp,stderr=fp,check=True)
 else:
    dc=Path(os.environ['TQ7_CKPT']);z=d/'save7';z.mkdir(exist_ok=True)
    opts=['--new-coordinator','--ckptdir',str(z),'--port-file',str(z/'port'),'-i','0']
    e=dict(env,USER='zhy',DMTCP_GZIP='0',DMTCP_COORD_HOST='127.0.0.1')
    paths=sorted([a for a in z.glob('saved*.dmtcp')if a.stat().st_size>10000000],key=lambda p:p.stat().st_mtime)
    if paths:
        assert json.loads((z/'plan').read_text())==plan
        cmd=[dc/'dmtcp_restart',*opts,paths[-1]]
        print('Resume',d.name,paths[-1].name,flush=True)
    else:
        (z/'plan').write_text(json.dumps(plan));flush([z/'plan'])
        cmd=[dc/'dmtcp_launch','--no-gzip',*opts,'/bin/bash','-c','exec "$@" >enc.log 2>&1','tq7',*argv]
    with (d/'session.log').open('ab')as log:
        p=subprocess.Popen(cmd,cwd=d,env=e,stdout=log,stderr=log)
        step=0 if not paths else int(paths[-1].stem[-1])+1
        while True:
            try:p.wait(timeout=29);break
            except subprocess.TimeoutExpired:pass
            with serial:
                if p.poll()!=None:break
                port=(z/'port').read_text().strip()
                r=subprocess.run([dc/'dmtcp_command','-p',port,'--bcheckpoint'],cwd=d,env=e,stdout=log,stderr=log,timeout=150)
                if r.returncode!=0:continue
                for i in range(80):
                    imgs=list(z.glob('ckpt_*.dmtcp'))
                    if len(imgs)==1 and not list(z.glob('*.temp')):break
                    time.sleep(.15)
                if len(imgs)==1:
                    flush([d/y for y in ['enc.log','enc.yuv','loop.bin','oracle.csv']]+imgs)
                    imgs[0].replace(z/('saved%d.dmtcp'%(step%2)));step+=1
                    print('saved',time.ctime(),d.parent.name,d.name,step,flush=True)
        assert p.returncode==0, (p.returncode,d)
 assert 'Total Time:'in (d/'enc.log').read_text()
 flush([d/y for y in ['enc.log','enc.yuv','loop.bin','oracle.csv']])
 meta.write_text(json.dumps(plan));flush([meta])
