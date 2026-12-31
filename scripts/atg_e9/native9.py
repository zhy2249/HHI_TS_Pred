"""Three-frame, real Current / E85-M / E9 transfer check. No full-sequence entry."""
from foundation import *
from streams import prefix
import fcntl,time,shutil
sys.path.insert(0,str(b8/'driver'))
from guard import guarded
tools=main/'runs/atg_e4_20261214/session/prefix/bin'
d=r/'independent';d.mkdir(exist_ok=True)
# New 10-bit title. Identity and positions fixed before encoding. Never use these rows in training.
case='lowdelay_MarketPlace_s160_f3_q37'
seq=w/'cfg/per-sequence/MarketPlace.cfg';cfg=w/'cfg/encoder_lowdelay_nx2High.cfg'
raw=Path.home()/'videos/classB'/re.search(r'InputFile\s*:\s*(\S+)',seq.read_text())[1]
assert raw.stat().st_size>=600*1920*1080*3
def one(args):
    model,exe,env0,mode=args
    dest=d/case/model;dest.mkdir(parents=True,exist_ok=True)
    with (dest/'running.lock').open('a')as lock:
        fcntl.flock(lock,fcntl.LOCK_NB|fcntl.LOCK_EX)
        enc=exe/'EncoderApp';dec=exe/'DecoderApp'
        cmd=list(map(str,[enc,'-c',cfg,'-c',seq,'-i',raw,'-fs',160,'-f',3,'-q',37,'-b',dest/'stream.bin','--TemporalSubsampleRatio=1','--PrintHexPSNR=1','--SEIDecodedPictureHash=1','-o',dest/'rec.yuv']))
        ticket=dict(case=case,mode=mode,encoder=sha(enc),decoder=sha(dec),env=env0,cmd=cmd,cfg=sha(cfg),sequence=sha(seq),size=raw.stat().st_size)
        req=dest/'request.json';stamp=dest/'ok.json'
        if stamp.exists()and stamp.stat().st_size:
            old=json.loads(stamp.read_text())
            assert old['job']==ticket and old['sha']==sha(dest/'stream.bin') and old['rec']==sha(dest/'rec.yuv')==sha(dest/'verify.yuv')
            print('verified saved',model,flush=True)
            return
        if req.exists():assert json.loads(req.read_text())==ticket
        else:req.write_text(json.dumps(ticket,indent=2))
        with req.open('rb')as fp:os.fsync(fp.fileno())
        log=dest/'encode.log'
        if not log.is_file() or 'Total Time:' not in log.read_text(errors='ignore'):
            opts=['--new-coordinator','--ckptdir',dest,'--interval','0']
            images=list(dest.glob('ckpt_EncoderApp_*.dmtcp'))
            env=dict(env0,USER=os.environ['USER'],HOME=str(Path.home()),PATH='/usr/bin:/bin',LANG='C',DMTCP_GZIP='1')
            if images:
                assert len(images)==1
                request=[tools/'dmtcp_restart',*opts,images[0]]
            else:request=[tools/'dmtcp_launch',*opts,'--gzip','/bin/bash','-c','log=$1; shift; exec "$@" > "$log" 2>&1','encoder',log,*cmd]
            print(time.asctime(),model,'resume'if images else 'begin',flush=True)
            with (dest/'process.log').open('a')as f:guarded(request,env,dest,w,tools,f)
        text=log.read_text()
        for token in ('SignPred:4','Tiles: 1x1','Slices: 1','Total Time:'):assert token in text,token
        if mode:
            assert f'ATG E8.1 encoder compiled=3 mode={mode}\n'in text
        if mode==14:assert 'ATG E9 encoder compiled=3 revision=S1 mode=14'in text
        if mode==11:assert 'profile=5 revision=CP3'in text
        poc=re.findall(r'^POC\s+(\d+).*?QP\s+(-?\d+)\s+\)\s+(\d+) bits .*?\[xY (\w+) xU (\w+) xV (\w+)\].*?\[MD5:([\w,]+)\]',text,re.M)
        assert [int(v[0])for v in poc]==[0,1,2]
        bits=count((dest/'stream.bin').read_bytes());assert sum(int(x[2])for x in poc)==bits
        dec_log=dest/'decode.log'
        with dec_log.open('wb')as fp:subprocess.run([dec,'-b',dest/'stream.bin','-o',dest/'verify.yuv'],env=clean(),cwd=dest,stdout=fp,stderr=fp,check=True)
        md=re.findall(r'\[MD5:([a-f0-9,]+),\(OK\)\]',dec_log.read_text())
        assert md==[z[-1]for z in poc]
        if mode:assert f'ATG E8.1 SPS mode={mode}\n'in dec_log.read_text()
        assert sha(dest/'rec.yuv')==sha(dest/'verify.yuv')and(dest/'rec.yuv').stat().st_size==1920*1080*9
        assert sha(enc)==ticket['encoder']and sha(dec)==ticket['decoder']
        stamp.write_text(json.dumps(dict(job=ticket,bits=bits,sha=sha(dest/'stream.bin'),rec=sha(dest/'rec.yuv'),poc=poc),indent=2))
        with stamp.open('rb')as fp:os.fsync(fp.fileno())
        print(time.asctime(),'verified',model,bits,flush=True)
def alljobs():
    os.environ.update(E4_INTERVAL='145',E4_QUEUE_LOCK=str(d/'checkpoint.lock'))
    jobs=[('Current',src,{},0),('E85-M',m,{'HHI_ATG_E85':'5'},11),('S1-med',r/'versions/S1',{},14)]
    with futures.ThreadPoolExecutor(3)as pool:list(pool.map(one,jobs))
    docs=[json.loads((d/case/x[0]/'ok.json').read_text())for x in jobs]
    assert len({x['rec']for x in docs})==1
    assert len({tuple(tuple(z[:2]+z[3:])for z in doc['poc'])for doc in docs})==1
    print('three verified, equal reconstruction',flush=True)
if __name__=='__main__':alljobs()
