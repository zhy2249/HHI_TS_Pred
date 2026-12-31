"""Predeclared untouched E10 native windows, LB_HIGH, three consecutive frames."""
from native import *
import inspect
from ledger import summary as checked_summary
import struct
# Official HHI binaries lack experimental TS banners. Require their frozen SHA in run().
verifier=inspect.getsource(checked_summary)
assert verifier.count("'TS_FIXED_PREDICTOR=current',")==1
exec(verifier.replace("'TS_FIXED_PREDICTOR=current',","").replace('def summary(','def official_summary('))
places=[('BQMall',416),('Johnny',224)]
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
        for x in rows(R/'cases.csv'):
            if x['title']==name:
                assert int(x['start'])>=start+3 or int(x['start'])+int(x['frames'])<=start
        for j,q in enumerate((22,27,32,37)):
            k=f'LB_{name}_s{start}_f3_q{q}'
            points.append(dict(case=k,title=name,start=start,frames=3,qp=q,category='C' if name=='BQMall'else'E',cpu_id=[0,2,6,8][j],cfg=sha(cfg),sequence=sha(seq),samples=hashlib.sha256(plain).hexdigest()))
    meta=dict(role='test only, no further fitting',cases=points,reference=json.loads((R/'identity.json').read_text())['reference'],candidates={'U2':dict(weights=sha(R/'U2/weights.json'),preferred=2)})
    path=folder/'scope.json'
    if path.exists():assert json.loads(path.read_text())==meta
    else:write(path,json.dumps(meta,indent=1));sync()
    return points
def run(pair):
    tag,record=pair
    name,k,qp=record['title'],record['case'],record['qp']
    start,n,core=record['start'],record['frames'],record['cpu_id']
    prog=REF if tag=='Current'else R/'versions'/tag
    mode=0 if tag=='Current'else (1 if tag=='U3'else 2)
    if tag!='Current':
        for wait in range(500):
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
        enc=P(tmp)/'enc.yuv';dec=P(tmp)/'dec.yuv'
        args=['taskset','-c',core,prog/'EncoderApp','-c',cfg,'-c',seq,'-i',src,'-fs',start,'-f',n,'-q',qp,'--TemporalSubsampleRatio=1','--PrintHexPSNR=1','--SEIDecodedPictureHash=1','-b',bit,'-o',enc]
        print(time.asctime(),'start',tag,k,flush=True)
        reuse=(tag=='Current'and name=='BQMall'and (dest/'encoder.log').exists())
        if reuse:
            for it in range(1200):
                s=(dest/'encoder.log').read_text()
                if 'Total Time:' in s:break
                time.sleep(2)
            assert 'Total Time:'in s
            cpu=rss=''
        else:
            s,cpu,rss=exec_checked(args,dest,'encoder.log')
        if tag!='Current':assert f'revision={tag} profile={mode}\n'in s
        check=official_summary if tag=='Current' else checked_summary
        a,psnr,seconds=check(dest/'encoder.log',n,bit.read_bytes(),60)
        s,dcpu,drss=exec_checked(['taskset','-c',core,prog/'DecoderApp','-b',bit,'-o',dec],dest)
        if tag!='Current':assert f'E10 decoder revision={tag} profile={mode}\n'in s
        md=re.findall(r'\[MD5:([a-f0-9,]+),\(OK\)\]',s)
        assert len(md)==n and md==[z[-1]for z in a]and (reuse or enc.read_bytes()==dec.read_bytes())
        b=count(bit.read_bytes())
        data=dict(record,scope='native3',name=tag,profile=mode,bits=b,file_bits=bit.stat().st_size*8,sha256=sha(bit),rate_kbps=b*60/n/1000,psnr_y_db=psnr[0],psnr_u_db=psnr[1],psnr_v_db=psnr[2],encoder=sha(prog/'EncoderApp'),decoder=sha(prog/'DecoderApp'),enc_sec=seconds,enc_cpu=cpu,enc_rss=rss,dec_cpu=dcpu,dec_rss=drss,md5=len(md),recon=sha(dec),encoder_recon=sha(enc) if not reuse else "",decoder_recon=sha(dec),check="hash_SEI"if reuse else "hash_SEI+samples",status='native')
        if tag!='Current':
            y=json.loads((folder/'Current'/k/'verified.json').read_text())
            for f in ('psnr_y_db','psnr_u_db','psnr_v_db','recon','decoder_recon','cfg','sequence','samples'):assert y[f]==data[f],(k,tag,f,y[f],data[f])
        write(rec,json.dumps(data,indent=2))
        print(time.asctime(),'verified',tag,k,flush=True);sync()
        return data
def start():
    plans=define()
    def lane(core):
        for x in plans:
            if x['cpu_id']!=core:continue
            for tag in ['Current','U2']:run((tag,x))
    with futures.ThreadPoolExecutor(4)as p:list(p.map(lane,[0,2,6,8]))
    finish()
def finish():
    a=[];scores=[]
    for name,pos in places:
        z={}
        for tag in ['Current','U2']:
            for q in [22,27,32,37]:
                v=json.loads((folder/tag/f'LB_{name}_s{pos}_f3_q{q}'/'verified.json').read_text())
                z[name,tag,q]=v;a.append(v)
        scores.append(curve(z,name,'Current','U2'))
    dump(folder/'points.csv',a);dump(folder/'curves.csv',scores)
    print(scores,flush=True);sync()
def third():
    plans=define()
    assert all((R/'U3'/x).exists()for x in ('weights.json','fixed.json','selected.csv'))
    boundary=folder/'freeze3.json'
    conf=dict(frozen=sha(R/'U3/weights.json'),positions=sha(folder/'scope.json'),method='U3',profile=1,selection='C/E development and resource envelope, no B')
    if boundary.exists():assert json.loads(boundary.read_text())==conf
    write(boundary,json.dumps(conf));sync()
    def lane(core):
        for x in plans:
            if x['cpu_id']!=core:continue
            path=folder/'Current'/x['case']/'verified.json'
            for it in range(500):
                if path.is_file():break
                time.sleep(3)
            assert path.exists()
            run(('U3',x))
    with futures.ThreadPoolExecutor(4)as p:list(p.map(lane,[0,2,6,8]))
    a=[];scores=[]
    for name,pos in places:
        z={}
        for tag in ['Current','U3']:
            for q in (22,27,32,37):
                v=json.loads((folder/tag/f'LB_{name}_s{pos}_f3_q{q}'/'verified.json').read_text());a.append(v);z[name,tag,q]=v
        scores.append(curve(z,name,'Current','U3'))
    dump(folder/'points3.csv',a);dump(folder/'curves3.csv',scores);print(scores);sync()
if __name__=='__main__':third()
