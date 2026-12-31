"""Small encoding-cost control only. Fixed CPU, mirror order, record all measurements."""
from foundation import *
from ledger import summary
import statistics as st,time,fcntl
assert os.sched_getaffinity(0)=={10}
cfg=w/'cfg/encoder_lowdelay_nx2High.cfg'
seq=w/'cfg/per-sequence/BasketballPass.cfg'
raw=Path.home()/'videos/classD/BasketballPass_416x240_50.yuv'
key='lowdelay_BasketballPass_s96_f2_q37'
group=r/'encodeCPU9'
group.mkdir(exist_ok=True)
ref=bycase()[key][2]
build={'Current':(src,{}),'E85-M':(m,{'HHI_ATG_E85':'5'}),'S8-12':(r/'versions/S8',{'HHI_ATG_E9':'12'}),'S9-14':(r/'versions/S9',{'HHI_ATG_E9':'14'})}
def point(rnd,pos,name):
    app,env=build[name]
    root=group/f'{rnd}-{pos}-{name}'
    receipt=root/'ok.json'
    if receipt.is_file()and receipt.stat().st_size:
        x=json.loads(receipt.read_text())
        assert x['encoder']==sha(app/'EncoderApp')and x['decoder']==sha(app/'DecoderApp')and x['stream']==sha(root/'stream.bin')
        assert x['output']==sha(root/'rec.yuv')==sha(root/'decoded.yuv')
        assert x['cfg']==sha(cfg)and x['seq']==sha(seq)and x['log']==sha(root/'enc.log')
        return x
    if root.exists():root.rename(root.with_name(root.name+'-partial-'+str(time.time_ns())))
    root.mkdir()
    stream=root/'stream.bin'
    command=[app/'EncoderApp','-c',cfg,'-c',seq,'-i',raw,'-fs','96','-f','2','-q','37','--TemporalSubsampleRatio=1','--PrintHexPSNR=1','--SEIDecodedPictureHash=1','-b',stream,'-o',root/'rec.yuv']
    print(time.asctime(),'start CPU',rnd,pos,name,flush=True)
    with (root/'enc.log').open('wb')as fp:subprocess.run(command,check=True,cwd=root,env=dict(clean(),**env),stdout=fp,stderr=fp)
    stdout=(root/'enc.log').read_text()
    assert 'SIMD=AVX2'in stdout
    if name=='Current':assert sha(stream)==sha(ref/'input.bin')
    elif name=='E85-M':
        assert 'revision=CP3'in stdout and 'mode=11'in stdout
        from remux import signal,rewrite
        assert stream.read_bytes()==signal(rewrite((ref/'input.bin').read_bytes(),ref,r/'rows'/key,2)[0],0xe855)
    else:
        stage,profile=name.split('-')
        assert f'revision={stage} mode={11+int(profile)}\n'in stdout
    if name=='Current':
        identity=json.loads((D/'atg_e9_20261217/part3/catalog.json').read_text())
        assert sha(app/'EncoderApp')==identity['reference_encoder']and sha(app/'DecoderApp')==identity['reference']
        assert all(w in stdout for w in ('SignPred:4','WPP:0','Slices: 1','Tiles: 1x1','Total Time:'))
        pocs=re.findall(r'^POC\s+(\d+)\s+.*?QP\s+(-?\d+)\s+\)\s+(\d+) bits .*?\[xY (\w+) xU (\w+) xV (\w+)\].*?\[MD5:([\w,]+)\]',stdout,re.M)
        assert len(pocs)==2 and sum(int(x[2])for x in pocs)==count(stream.read_bytes())
        def to_float(x):return struct.unpack('>d',bytes.fromhex(x.zfill(16)))[0]
        a=pocs
        b=[st.mean(to_float(x[3+j])for x in a)for j in range(3)]
        c=float(re.search(r'Total Time:\s+([0-9.]+) sec',stdout)[1])
        summary_info=re.search(r'^\s*2\s+a\s+([0-9.]+)\s+(?:[0-9.]+\s+){4}(\w+)\s+(\w+)\s+(\w+)',stdout,re.M)
        assert all(abs(b[j]-to_float(summary_info[2+j]))<1.e-9 for j in range(3))
        assert abs(float(summary_info[1])-count(stream.read_bytes())*50/2000.)<.000051
    else:a,b,c=summary(root/'enc.log',2,stream.read_bytes(),50)
    assert [z[-1]for z in a]==json.loads((ref/'ready.json').read_text())['md5']
    with (root/'dec.log').open('wb')as fp:subprocess.run([app/'DecoderApp','-b',stream,'-o',root/'decoded.yuv'],cwd=root,env=clean(),stdout=fp,stderr=fp,check=True)
    assert sha(root/'decoded.yuv')==sha(root/'rec.yuv') and (root/'dec.log').read_text().count('(OK)')==2
    x=dict(method=name,case=key,round=rnd,position=pos,cpu_sec=c,bits=count(stream.read_bytes()),file_bits=8*stream.stat().st_size,psnr_y_db=b[0],psnr_u_db=b[1],psnr_v_db=b[2],stream=sha(stream),encoder=sha(app/'EncoderApp'),decoder=sha(app/'DecoderApp'),output=sha(root/'rec.yuv'),cfg=sha(cfg),seq=sha(seq),log=sha(root/'enc.log'),boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip(),core=10)
    receipt.write_text(json.dumps(x,indent=2))
    subprocess.run(['sync','-f',group],check=True)
    print(time.asctime(),'accepted',name,c,flush=True)
    return x
with (r/'clocks/timer.lock').open('a') as lock:
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    items=[]
    for rnd in [0,1]:
        order=list(build)[::1 if rnd==0 else -1]
        for pos,name in enumerate(order):
            items.append(point(rnd,pos,name))
            save(group/'all.csv',items)
    assert len({v['output']for v in items})==1
    summaries=[]
    for name in build:
        a=[x for x in items if x['method']==name]
        assert len({v['stream']for v in a})==1
        u=st.mean(v['cpu_sec'] for v in a)
        summaries.append(dict(method=name,mean_sec=u,pct_Current=100*u/summaries[0]['mean_sec'] if summaries else 100.,bits=a[0]['bits'],hosts=len({v['boot'] for v in a})))
    save(group/'means.csv',summaries)
    print('complete',summaries)
    subprocess.run(['sync','-f',group],check=True)
