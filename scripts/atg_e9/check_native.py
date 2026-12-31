"""Run only the selected short points. Four independent checks: identity, rate, POC hashes and sample comparison."""
from foundation import *
from ledger import summary
from price9 import digits
import time,shutil,tempfile
def decode(exe,path,dest,k,n,p,ver,write=True):
    dest.mkdir(parents=True,exist_ok=True)
    raw=dest/'rec.yuv';log=dest/'decoder.log'
    args=[str(exe),'-b',str(path)]
    if write:args+=['-o',str(raw)]
    with log.open('wb')as fp:
        ret=subprocess.run(args,env=clean(),stdout=fp,stderr=fp,cwd=dest)
    s=log.read_text(errors='ignore');md=re.findall(r'\[MD5:([a-f0-9,]+),\(OK\)\]',s)
    expect=json.loads((p/'ready.json').read_text())['md5']
    if ret.returncode or md!=expect or len(md)!=n or (ver>=0 and f'ATG E9 SPS profile={ver}' not in s):
        raise RuntimeError((k,ret.returncode,len(md),n,s[-450:]))
    return dict(case=k,frames=n,profile=ver,decoder=sha(exe),input=sha(path),checked=len(md),output=sha(raw)if write else '',sec=float(re.search(r'Total Time:\s+([0-9.]+) sec',s)[1]))
def batch(arch,exe,ver,tags,limit=0):
    root=r/arch;exe=Path(exe).resolve()
    choices=sorted([x for x in cases()if x[0]in tags],key=lambda v:(v[2],-int(v[1].split('_q')[-1]),v[1]))
    if limit:choices=choices[:limit]
    saved=[]
    for tag,k,n,p in choices:
        dest=root/k/'native'
        bit=root/k/'stream.bin'
        status=dest/'receipt.json'
        if status.exists()and status.stat().st_size:
            u=json.loads(status.read_text())
            if u['input']==sha(bit)and u['decoder']==sha(exe)and u['checked']==n and u['profile']==ver:
                saved.append(u);continue
        proof=decode(exe,bit,dest,k,n,p,ver)
        with tempfile.TemporaryDirectory(dir=r)as tmp:
            y=Path(tmp)/'base.yuv';log=Path(tmp)/'cur.log'
            with log.open('wb')as fp:
                subprocess.run([src/'DecoderApp','-b',p/'input.bin','-o',y],env=clean(),stdout=fp,stderr=fp,cwd=tmp,check=True)
            assert log.read_text().count('(OK)')==n and sha(y)==proof['output'],k
            proof.update(reference=sha(src/'DecoderApp'),cur_sha=sha(y))
        (dest/'rec.yuv').unlink()
        status.write_text(json.dumps(proof,indent=2))
        with status.open('rb')as fp:os.fsync(fp.fileno())
        saved.append(proof)
        print(time.asctime(),k,n,proof['sec'],flush=True)
    save(root/'decoded.csv',saved)
def encode(exe,k,ver,output,match=None):
    tag,n,p=bycase()[k];ex=Path(exe).resolve()
    assert n<=4
    config,title,start,length,qp=k.split('_')
    assert config in ('lowdelay','randomaccess')
    fps=digits[title];start=int(start[1:]);qp=int(qp[1:])
    cfg=w/'cfg'/('encoder_'+config+'_nx2High.cfg');seq=w/'cfg/per-sequence'/(title+'.cfg')
    raw=next((Path.home()/'videos').glob('class*/'+re.search(r'InputFile\s*:\s*(\S+)',seq.read_text())[1]))
    dest=Path(output).resolve();dest.mkdir(exist_ok=False,parents=True)
    stream=dest/'stream.bin';rec=dest/'encoder.yuv'
    args=[ex/'EncoderApp','-c',cfg,'-c',seq,'-i',raw,'-fs',str(start),'-f',str(n),'-q',str(qp),'--TemporalSubsampleRatio=1','--PrintHexPSNR=1','--SEIDecodedPictureHash=1','-b',stream,'-o',rec]
    details=dict(case=k,start=start,n=n,qp=qp,cfg=sha(cfg),sequence=sha(seq),encoder=sha(args[0]),profile=ver,command=list(map(str,args)),data_bytes=raw.stat().st_size)
    (dest/'request.json').write_text(json.dumps(details,indent=2))
    env=dict(clean(),HHI_ATG_E9=str(ver))
    print(time.asctime(),'encode',k,ver,flush=True)
    with (dest/'encoder.log').open('wb')as fp:subprocess.run(args,env=env,stdout=fp,stderr=fp,check=True,cwd=w)
    text=(dest/'encoder.log').read_text()
    assert 'ATG E9 encoder compiled='in text and f"mode={11+ver if ver else 0}\n"in text
    poc,psnr,sec=summary(dest/'encoder.log',n,stream.read_bytes(),fps)
    assert [v[-1]for v in poc]==json.loads((p/'ready.json').read_text())['md5']
    z=decode(ex/'DecoderApp',stream,dest,k,n,p,ver)
    assert z['output']==sha(rec)
    if match:assert stream.read_bytes()==Path(match).read_bytes(),(sha(stream),sha(Path(match)))
    z.update(bits=count(stream.read_bytes()),encoder=details['encoder'],bytes=stream.stat().st_size,seconds=sec,psnr=psnr,exact=bool(match))
    (dest/'verified.json').write_text(json.dumps(z,indent=2))
    print(time.asctime(),'native verified',k,ver,z['bits'],flush=True)
if __name__=='__main__':
    if not __debug__:raise ValueError('Do not disable checks')
    cmd,group,exe,v,subset,*opt=sys.argv[1:]
    if cmd=='batch':batch(group,exe,int(v),subset.split(','),int(opt[0])if opt else 0)
    if cmd=='encode':encode(exe,subset,int(v),group,opt[0]if opt else None)
