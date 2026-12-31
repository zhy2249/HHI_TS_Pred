"""Predeclared untouched E10.4 native windows, LB_HIGH, three consecutive frames."""
from native104 import *
import inspect
from ledger import summary as checked_summary
import struct
# Official HHI binaries lack experimental TS banners. Require their frozen SHA in run().
verifier=inspect.getsource(checked_summary)
assert verifier.count("'TS_FIXED_PREDICTOR=current',")==1
exec(verifier.replace("'TS_FIXED_PREDICTOR=current',","").replace('def summary(','def official_summary('))
places=[('RaceHorsesC',246),('FourPeople',288)]
folder=R/'independent'
def define():
    points=[]
    for name,start in places:
        seq=W/'cfg/per-sequence'/f'{name}.cfg'
        src=next((P.home()/'videos').glob('class*/'+re.search(r'InputFile\s*:\s*(\S+)',seq.read_text())[1]))
        cfg=W/'cfg/encoder_lowdelay_nx2High.cfg';assert sha(cfg)==json.loads((R/'identity.json').read_text())['cfg']
        val=lambda k:int(re.search(k+r'\s*:\s*(\d+)',seq.read_text())[1])
        assert val('InputBitDepth')==8 and val('InputChromaFormat')==420
        stride=val('SourceWidth')*val('SourceHeight')*3//2
        assert src.stat().st_size%stride==0 and src.stat().st_size//stride>=val('FramesToBeEncoded')>=start+3
        with src.open('rb')as fp:
            fp.seek(start*stride);plain=fp.read(3*stride)
        assert len(plain)==3*stride
        for x in rows(R/'cases.csv')+rows(M3/'Final/native_points.csv')+rows(M2/'Final/native_points.csv')+rows(M1/'Final/native_points.csv'):
            if x['title']==name:
                assert int(x['start'])>=start+3 or int(x['start'])+int(x['frames'])<=start
        for j,q in enumerate((22,27,32,37)):
            k=f'LB_{name}_s{start}_f3_q{q}'
            points.append(dict(case=k,title=name,start=start,frames=3,qp=q,category='C' if name=='RaceHorsesC'else'E',cpu_id=[0,2,6,8][j if name=='RaceHorsesC' else 3-j],cfg=sha(cfg),sequence=sha(seq),samples=hashlib.sha256(plain).hexdigest()))
    meta=dict(role='test only, no further fitting',cases=points,reference=json.loads((R/'identity.json').read_text())['reference'],split='current first and one selected frozen candidate')
    path=folder/'scope.json'
    if path.exists():assert json.loads(path.read_text())==meta
    else:write(path,json.dumps(meta,indent=1));sync()
    return points
sys.path.insert(0,str(W.parents[1]/'atg-e85-model/HHI_TS_pred/runs/atg_e85_classb_20261216/driver'))
from guard import guarded
tools=MAIN/'runs/atg_e4_20261214/session/prefix/bin'
os.environ.update(E4_INTERVAL='80',E4_QUEUE_LOCK=str(R/'checkpoints.lock'))
def run(pair):
    tag,record=pair
    name,k,qp=record['title'],record['case'],record['qp']
    start,n,core=record['start'],record['frames'],record['cpu_id']
    prog=REF if tag=='Current'else R/'versions'/tag
    mode=0 if tag=='Current'else 1
    if tag!='Current':
        for wait in range(240):
            if (prog/'identity.json').exists()and (R/tag/'smoke.csv').exists():break
            time.sleep(3)
    for app in ['EncoderApp','DecoderApp']:
        if tag=='Current':assert sha(prog/app)==json.loads((R/'identity.json').read_text())['reference'][app]
        else:checkapp(tag,app)
    cfg=W/'cfg/encoder_lowdelay_nx2High.cfg';seq=W/'cfg/per-sequence'/f'{name}.cfg'
    src=next((P.home()/'videos').glob('class*/'+re.search(r'InputFile\s*:\s*(\S+)',seq.read_text())[1]))
    assert sha(cfg)==record['cfg'] and sha(seq)==record['sequence']
    dest=folder/tag/k;dest.mkdir(exist_ok=True,parents=True)
    bit=dest/'stream.bin';rec=dest/'verified.json'
    if rec.is_file():
        data=json.loads(rec.read_text())
        assert data['encoder']==sha(prog/'EncoderApp')and data['decoder']==sha(prog/'DecoderApp')and data['sha256']==sha(bit)
        return data
    with tempfile.TemporaryDirectory(dir=dest)as tmp:
        enc=dest/'rec.yuv';dec=P(tmp)/'dec.yuv'
        args=['taskset','-c',core,prog/'EncoderApp','-c',cfg,'-c',seq,'-i',src,'-fs',start,'-f',n,'-q',qp,'--TemporalSubsampleRatio=1','--PrintHexPSNR=1','--SEIDecodedPictureHash=1','-b',bit,'-o',enc]
        print(time.asctime(),'start',tag,k,flush=True)
        reuse=False
        # Only the approved video binary and these video assets run in the checkpoint process.
        env=dict(USER=os.environ['USER'],HOME=str(P.home()),PATH='/usr/bin:/bin',LANG='C',DMTCP_GZIP='1')
        log=dest/'encode.log'
        cli=[str(k)for k in args[3:]]
        conf=dict(id=sha(prog/'EncoderApp'),raw=record['samples'],app=cli)
        meta=dest/'runplan.json'
        if meta.exists():assert json.loads(meta.read_text())==conf
        else:write(meta,json.dumps(conf))
        if not log.exists()or 'Total Time:' not in log.read_text(errors='ignore'):
            images=list(dest.glob('ckpt_EncoderApp_*.dmtcp'))
            assert len(images)<=1
            opt=['--new-coordinator','--ckptdir',dest,'--interval','0']
            cmd=([tools/'dmtcp_restart',*opt,images[0]] if images else [tools/'dmtcp_launch',*opt,'--gzip','/bin/bash','-c','log=$1; shift; exec "$@" > "$log" 2>&1','encoder',log,*cli])
            print('resume'if images else 'starting',tag,k,flush=True)
            os.sched_setaffinity(0,{core+int(os.environ.get('E104_LANE',0))})
            with (dest/'guard.log').open('ab')as fp:guarded(cmd,env,dest,dest,tools,fp)
        s=log.read_text();cpu=rss=''
        shutil.copyfile(log,dest/'encoder.log')
        if tag!='Current':assert f'revision={tag} profile={mode}\n'in s
        check=official_summary if tag=='Current' else checked_summary
        a,psnr,seconds=check(dest/'encoder.log',n,bit.read_bytes(),30 if name=='RaceHorsesC'else 60)
        s,dcpu,drss=exec_checked(['taskset','-c',core,prog/'DecoderApp','-b',bit,'-o',dec],dest)
        if tag!='Current':assert f'E10.4 decoder revision={tag} profile={mode}\n'in s
        md=re.findall(r'\[MD5:([a-f0-9,]+),\(OK\)\]',s)
        assert len(md)==n and md==[z[-1]for z in a]and (reuse or enc.read_bytes()==dec.read_bytes())
        b=count(bit.read_bytes())
        data=dict(record,scope='native3',name=tag,profile=mode,bits=b,file_bits=bit.stat().st_size*8,sha256=sha(bit),rate_kbps=b*(30 if name=='RaceHorsesC'else 60)/n/1000,psnr_y_db=psnr[0],psnr_u_db=psnr[1],psnr_v_db=psnr[2],encoder=sha(prog/'EncoderApp'),decoder=sha(prog/'DecoderApp'),enc_sec=seconds,enc_cpu=cpu,enc_rss=rss,dec_cpu=dcpu,dec_rss=drss,md5=len(md),recon=sha(dec),encoder_recon=sha(enc) if not reuse else "",decoder_recon=sha(dec),check="hash_SEI"if reuse else "hash_SEI+samples",status='native_checkpoint')
        if tag!='Current':
            y=json.loads((folder/'Current'/k/'verified.json').read_text())
            for f in ('psnr_y_db','psnr_u_db','psnr_v_db','recon','decoder_recon','cfg','sequence','samples'):assert y[f]==data[f],(k,tag,f,y[f],data[f])
        write(rec,json.dumps(data,indent=2))
        print(time.asctime(),'verified',tag,k,flush=True);sync()
        return data


def start(tag):
    plans=define()
    if tag!='Current':
        proof=folder/('freeze_'+tag+'.json')
        z=dict(tag=tag,selection='C/E development, held-out positions only used for verification',apps=json.loads((R/'versions'/tag/'identity.json').read_text()),scope=sha(folder/'scope.json'))
        if proof.exists():assert z==json.loads(proof.read_text())
        write(proof,json.dumps(z,indent=1));sync()
    def lane(core):
        for x in plans:
            if x['cpu_id']!=core:continue
            if tag!='Current':
                for _ in range(600):
                    if (folder/'Current'/x['case']/'verified.json').exists():break
                    time.sleep(3)
                assert (folder/'Current'/x['case']/'verified.json').exists()
            try:run((tag,x))
            except subprocess.CalledProcessError:
                home=folder/tag/x['case']
                if not list(home.glob('ckpt_EncoderApp_*.dmtcp'))or(home/'verified.json').exists():raise
                for f0 in P('/proc').glob('[0-9]*/cwd'):
                    try:assert f0.resolve()!=home
                    except OSError:pass
                old=R/'checkpoint-failure'/(tag+'-'+home.name+'-'+str(time.time_ns()))
                old.parent.mkdir(exist_ok=True);home.rename(old)
                print('repeat interrupted point',home,flush=True);run((tag,x))
    with futures.ThreadPoolExecutor(4)as p:list(p.map(lane,[0,2,6,8]))
    a=[];scores=[]
    for name,pos in places:
        z={}
        for model in (['Current',tag]if tag!='Current'else ['Current']):
            for q in (22,27,32,37):
                v=json.loads((folder/model/f'LB_{name}_s{pos}_f3_q{q}'/'verified.json').read_text())
                a.append(v);z[name,model,q]=v
        if tag!='Current':scores.append(curve(z,name,'Current',tag))
    dump(folder/(tag+'_points.csv'),a)
    if scores:dump(folder/(tag+'_curves.csv'),scores)
    print(tag,len(a),'points checked');sync()
if __name__=='__main__':start(sys.argv[1])






