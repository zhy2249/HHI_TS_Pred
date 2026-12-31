from native11 import *
from ledger import summary as summary_ts
import fcntl,inspect
official=inspect.getsource(summary_ts).replace("'TS_FIXED_PREDICTOR=current',","").replace('def summary(','def official_summary(')
exec(official)
sys.path.insert(0,str(W.parents[1]/'atg-e85-model/HHI_TS_pred/runs/atg_e85_classb_20261216/driver'))
from guard import guarded
tools=MAIN/'runs/atg_e4_20261214/session/prefix/bin'
os.environ.update(E4_INTERVAL='95',E4_QUEUE_LOCK=str(R/'checkpoints.lock'))
def device(title,start,n):
    cfg=W/'cfg/encoder_lowdelay_nx2High.cfg';seq=W/'cfg/per-sequence'/(title+'.cfg')
    src=next((P.home()/'videos').glob('class*/'+re.search(r'InputFile\s*:\s*(\S+)',seq.read_text())[1]))
    val=lambda k:int(re.search(k+r'\s*:\s*(\d+)',seq.read_text())[1])
    assert val('InputBitDepth')==8 and val('InputChromaFormat')==420 and sha(cfg)==json.loads((R/'identity.json').read_text())['cfg']
    stride=val('SourceWidth')*val('SourceHeight')*3//2
    assert 0<n<=32 and start>=0 and start+n<=val('FramesToBeEncoded')
    with src.open('rb')as fp:
        fp.seek(start*stride);data=fp.read(n*stride)
    assert len(data)==n*stride
    return src,seq,cfg,val('FrameRate'),hashlib.sha256(data).hexdigest()
def launch(home,cli,envargs,core,meta):
    env=dict(USER=os.environ['USER'],HOME=str(P.home()),PATH='/usr/bin:/bin',LANG='C',DMTCP_GZIP='1',**envargs)
    args=list(map(str,cli));meta=dict(meta,program=sha(args[0]),command=args,options=envargs)
    home.mkdir(parents=True,exist_ok=True)
    mark=home/'launch.json'
    if mark.exists():assert json.loads(mark.read_text())==meta
    else:write(mark,json.dumps(meta,indent=1));sync()
    log=home/'encode.log'
    if log.is_file()and 'Total Time:' in log.read_text(errors='ignore'):return
    images=list(home.glob('ckpt_EncoderApp_*.dmtcp'));assert len(images)<=1
    opt=['--new-coordinator','--ckptdir',home,'--interval','0']
    os.sched_setaffinity(0,{core})
    cmd=([tools/'dmtcp_restart',*opt,images[0]]if images else [tools/'dmtcp_launch',*opt,'--gzip','/bin/bash','-c','log=$1; shift; exec "$@" > "$log" 2>&1','encoder',log,*args])
    print(time.asctime(),'resume'if images else'launch',home.parent.name,home.name,core,flush=True)
    try:
        with(home/'guard.log').open('ab')as fp:guarded(cmd,env,home,home,tools,fp)
    except subprocess.CalledProcessError:
        if not images:raise
        for a in P('/proc').glob('[0-9]*/cwd'):
            try:assert a.resolve()!=home
            except OSError:pass
        failed=R/'interruptions'/f'{home.parent.name}-{home.name}-{time.time_ns()}'
        failed.parent.mkdir(exist_ok=True);home.rename(failed);home.mkdir()
        write(mark,json.dumps(meta,indent=1));sync()
        cmd=[tools/'dmtcp_launch',*opt,'--gzip','/bin/bash','-c','log=$1; shift; exec "$@" > "$log" 2>&1','encoder',log,*args]
        print('repeat failed checkpoint',home.name,flush=True)
        with(home/'guard.log').open('ab')as fp:guarded(cmd,env,home,home,tools,fp)
def params(home,exe,z):
    n,start,q=map(int,(z['frames'],z['start'],z['qp']))
    title=z['title']
    src,seq,cfg,fps,h= device(title,start,n)
    args=[exe,'-c',cfg,'-c',seq,'-i',src,'-fs',start,'-f',n,'-q',q,'--TemporalSubsampleRatio=1','--PrintHexPSNR=1','--SEIDecodedPictureHash=1','-b',home/'stream.bin','-o',home/'rec.yuv']
    meta=dict(raw=h,sequence=sha(seq),cfg=sha(cfg))
    return args,meta,fps
def read_valid(f):
    try:return json.loads(f.read_text())
    except (ValueError,OSError):return None

