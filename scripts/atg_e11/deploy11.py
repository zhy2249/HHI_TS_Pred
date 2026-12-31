from native11 import *
from quant11 import build
def roster(tag):
    return {j+1:q.split()[0]for j,q in enumerate((R/tag/'order.txt').read_text().splitlines())}
def validate(tag,quick=False,workers=4):
    exe=checkapp(tag);names=roster(tag);ref=baseline()
    plan=[]
    for case in sorted(sources(DEV+PRIMARY+CHECK),key=lambda a:(a[2],a[1].split('_q')[-1]!='37','RaceHorsesC'not in a[1],a[1])):
        sc,k,n,p=case
        assert k in ref
        if quick and k!='lowdelay_RaceHorsesC_s224_f3_q37':continue
        for profile,model in ({0:'Current',**names} if quick else names).items():
            plan.append((case,profile,model))
    def single(row):
        (sc,k,n,p),v,m=row
        stream=R/tag/'streams'/m/k/'stream.bin'if v else p/'input.bin'
        dest=R/tag/'decoded'/m/k
        try:
            out=decode(tag,exe,v,stream,dest,k,n,p,ref[k])
            print('ok',k,v,out['md5'],flush=True)
            return dict(method=m,**out)
        except Exception as x:
            print('ERROR',m,k,str(x)[:410],flush=True)
            if not quick:raise
    with futures.ThreadPoolExecutor(workers) as pool:records=[x for x in pool.map(single,plan)if x]
    assert len(records)==len(plan)and len(plan)>0
    dump(R/tag/('smoke.csv'if quick else 'decoded.csv'),records)
    print(tag,'checked',len(records),sum(t['md5'] for t in records));sync()
def encode(tag,v,k,label,tool=None,default=False):
    sc,k,n,p=at(k)
    assert sc in DEV+CHECK and n<=4
    title=k.split('_')[1];start=int(k.split('_')[2][1:]);qp=int(k.split('_q')[1])
    assert title in TITLES
    exe=tool or checkapp(tag,'EncoderApp')
    dec=checkapp(tag)
    cfg=W/'cfg/encoder_lowdelay_nx2High.cfg';seq=W/'cfg/per-sequence'/(title+'.cfg')
    assert sha(cfg)==json.loads((R/'identity.json').read_text())['cfg']
    raw=next((P.home()/'videos').glob('class*/'+re.search(r'InputFile\s*:\s*(\S+)',seq.read_text())[1]))
    dest=R/tag/'native'/label/k;dest.mkdir(parents=True,exist_ok=True)
    match=R/tag/'streams'/roster(tag)[v]/k/'stream.bin' if v else p/'input.bin'
    rawsha=baseline()[k]
    status=dest/'verified.json'
    if status.exists():
        u=json.loads(status.read_text())
        assert u['encoder']==sha(exe) and u['decoder']==sha(dec) and u['input']==sha(match)==sha(dest/'stream.bin') and u['samples']==rawsha
        return u
    with tempfile.TemporaryDirectory(dir=dest)as tmp:
        stream=dest/'stream.bin';enc=P(tmp)/'encoder.yuv'
        args=[exe,'-c',cfg,'-c',seq,'-i',raw,'-fs',start,'-f',n,'-q',qp,'--TemporalSubsampleRatio=1','--PrintHexPSNR=1','--SEIDecodedPictureHash=1','-b',stream,'-o',enc]
        env=clean()if default or tool else dict(clean(),HHI_ATG_E11_POLICY=str(v))
        write(dest/'request.json',json.dumps(dict(sequence=sha(seq),cfg=sha(cfg),encoder=sha(exe),mode=v,default=default,command=list(map(str,args))),indent=2))
        print(time.asctime(),'encode',tag,label,k,v,flush=True)
        s,cpu,rss=exec_checked(args,dest,'encoder.log',env)
        assert tool or f'revision={tag} policy={v}\n'in s
        assert sha(enc)==rawsha,(dest,'encoder_yuv',sha(enc),rawsha)
        assert stream.read_bytes()==match.read_bytes(),(dest,sha(stream),sha(match),count(stream.read_bytes()),count(match.read_bytes()))
        proof=decode(tag,dec,v,stream,dest,k,n,p,rawsha)
        proof.update(encoder=sha(exe),enc_cpu=cpu,enc_rss=rss,bits=count(stream.read_bytes()),file_bytes=stream.stat().st_size,expected=sha(match),enc_samples=sha(enc),label=label)
        write(status,json.dumps(proof,indent=2))
        sync()
        print(time.asctime(),'verified',k,v,proof['bits'],cpu,flush=True)
        return proof


