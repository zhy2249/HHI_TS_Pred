"""Fresh 10-bit B probe. Exactly four 8-picture Current points, no implicit expansion."""
from foundation import *
import fcntl, time, sys, os
sys.path.insert(0,str(b8/'driver'))
from guard import guarded
tools=main/'runs/atg_e4_20261214/session/prefix/bin'
d=r/'fresh'
seq=w/'cfg/per-sequence/RitualDance.cfg'
cfg=w/'cfg/encoder_lowdelay_nx2High.cfg'
raw=Path.home()/'videos/classB/RitualDance_1920x1080_60fps_10bit_420.yuv'
assert raw.stat().st_size>=600*1920*1080*3
def one(q):
    assert q in [22,27,32,37]
    key=f'lowdelay_RitualDance_s256_f8_q{q}'
    path=d/key;path.mkdir(exist_ok=True,parents=True)
    with (path/'lock').open('a')as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        enc=src/'EncoderApp';dec=src/'DecoderApp'
        stream=path/'stream.bin';rec=path/'rec.yuv'
        cmd=list(map(str,[enc,'-c',cfg,'-c',seq,'-i',raw,'-fs',256,'-f',8,'-q',q,'--TemporalSubsampleRatio=1','--PrintHexPSNR=1','--SEIDecodedPictureHash=1','-b',stream,'-o',rec]))
        job=dict(key=key,version='Current',encoder=sha(enc),decoder=sha(dec),cfg=sha(cfg),seq=sha(seq),cmd=cmd,size=raw.stat().st_size)
        assert job['encoder']=='ef7d35d30b16b12e9296ca0acdd953abe258bc1e894354acff4be91b91caf799'
        req=path/'plan.json';ok=path/'ok.json';log=path/'encode.log'
        if ok.is_file()and ok.stat().st_size:
            s=json.loads(ok.read_text())
            assert s['job']==job and s['log']==sha(log) and s['sha']==sha(stream) and s['rec']==sha(rec)==sha(path/'verify.yuv')
            print('retained',key,flush=True);return
        if req.exists()and req.stat().st_size>0:assert json.loads(req.read_text())==job
        else:req.write_text(json.dumps(job,indent=2))
        with req.open('rb')as f:os.fsync(f.fileno())
        if not log.is_file()or 'Total Time:' not in log.read_text(errors='ignore'):
            env=dict(USER=os.environ['USER'],HOME=str(Path.home()),PATH='/usr/bin:/bin',LANG='C',DMTCP_GZIP='1')
            images=list(path.glob('ckpt_EncoderApp_*.dmtcp'));assert len(images)<=1
            opts=['--new-coordinator','--ckptdir',path,'--interval','0']
            runner=[tools/'dmtcp_restart',*opts,images[0]] if images else [tools/'dmtcp_launch',*opts,'--gzip','/bin/bash','-c','log=$1; shift; exec "$@" > "$log" 2>&1','encoder',log,*cmd]
            print(time.asctime(),key,'resume'if images else 'begin',flush=True)
            with (path/'process.log').open('a') as f:guarded(runner,env,path,w,tools,f)
        txt=log.read_text()
        assert 'Total Time:'in txt and 'SignPred:4'in txt and 'Tiles: 1x1'in txt and 'Slices: 1'in txt
        md=re.findall(r'\[MD5:([0-9a-f,]+)\]',txt)
        assert len(md)==8 and [int(k)for k in re.findall(r'^POC\s+(\d+)',txt,re.M)]==list(range(8))
        assert sum(map(int,re.findall(r'^POC.*?\)\s+(\d+) bits',txt,re.M)))==count(stream.read_bytes())
        dl=path/'decode.log'
        with dl.open('wb')as f:subprocess.run([dec,'-b',stream,'-o',path/'verify.yuv'],env=clean(),cwd=path,stdout=f,stderr=f,check=True)
        assert md==re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',dl.read_text())
        assert rec.stat().st_size==8*1920*1080*3 and sha(rec)==sha(path/'verify.yuv')
        ok.write_text(json.dumps(dict(job=job,sha=sha(stream),log=sha(log),rec=sha(rec),md5=md),indent=2))
        for f in (ok,rec,stream,path/'verify.yuv',log,dl):
            with f.open('rb')as fp:os.fsync(fp.fileno())
        print(time.asctime(),key,'verified',flush=True)
if __name__=='__main__':
    d.mkdir(exist_ok=True)
    spec=dict(name='S2',development=['history','main','classB','dev32','stability'],hold=['unseen32','freshB'],reference='E85-M',baseline='retrained Current',primary='s2_med',secondary=['s2_high','s2_lite'],hashes={str(f.relative_to(w)):sha(f) for f in sorted([*list((r/'temporal').glob('*.fit')),*list((r/'projection').glob('*.fit')),t/'land2.hpp',t/'temporal9.cpp'])})
    p=d/'freeze.json'
    if p.exists():assert json.loads(p.read_text())==spec
    else:p.write_text(json.dumps(spec,indent=2)+'\n')
    with p.open('rb')as f:os.fsync(f.fileno())
    os.environ.update(E4_INTERVAL='77',E4_QUEUE_LOCK=str(d/'ckpt.lock'))
    with futures.ThreadPoolExecutor(4)as pool:list(pool.map(one,[22,27,32,37]))
    print('complete',flush=True)

