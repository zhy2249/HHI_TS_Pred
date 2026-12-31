from native import *
from streams import nal,typ
import struct
layout=[('BQMall',137),('Johnny',333)]
def verify(k):
    info=jsonfile(R/'native-plan.json')
    for f,h in info['sha'].items():assert sha(P0/f)==h
    t,start=k
    s=W/'cfg/per-sequence'/(t+'.cfg');c=W/'cfg/encoder_lowdelay_nx2High.cfg'
    get=lambda a:re.search(a+r'\s*:\s*(\S+)',s.read_text())[1]
    v,=list((home/'videos').glob('class*/'+get('InputFile')))
    w=int(get('SourceWidth'));h=int(get('SourceHeight'));size=w*h*3//2
    assert get('InputBitDepth')=='8' and get('FrameRate')=='60'
    with v.open('rb')as f:
        f.seek(start*size);raw=f.read(3*size)
    assert len(raw)==3*size and sha(c)==sha(P0/'cfg'/c.name)
    return dict(title=t,start=start,name=t+f'_s{start}_f3_q32',width=w,height=h,seq=str(s),seqhash=sha(s),cfg=str(c),confighash=sha(c),input=str(v),source=hashlib.sha256(raw).hexdigest(),plan=sha(R/'native-plan.json'))
def job(t):
    m,side=t
    k=m['name'];path=R/'check'/k/side;path.mkdir(parents=True,exist_ok=True)
    enc=(P3/'Capture')if side=='Current'else R/'Track4'
    dec=W.parent.parent/'atg-tq3/HHI_TS_pred/bin/release/DecoderApp' if side=='Current'else P0/'bin/release/DecoderApp'
    cmd=list(map(str,[enc,'-c',m['cfg'],'-c',m['seq'],'-i',m['input'],'-fs',m['start'],'-f',3,'-q',32,'--TemporalSubsampleRatio=1','--PrintHexPSNR=1','--SEIDecodedPictureHash=1','-b','trial.bin','-o','rec.yuv']))
    sig=dict(**m,cmd=cmd,encoder=sha(enc),decoder=sha(dec))
    p=path/'job.json'
    if p.exists():assert jsonfile(p)==sig
    else:p.write_text(json.dumps(sig,indent=1))
    if not(path/'trial.bin').exists():
       with (path/'enc.log').open('wb')as f:subprocess.run(cmd,cwd=path,stdout=f,stderr=subprocess.STDOUT,check=True)
    with (path/'dec.log').open('wb')as f:subprocess.run([dec,'-b','trial.bin','-o','out.yuv','--OutputBitDepth=10'],cwd=path,stdout=f,stderr=subprocess.STDOUT,check=True)
    assert sha(path/'rec.yuv')==sha(path/'out.yuv')and (path/'rec.yuv').stat().st_size==m['width']*m['height']*9
    clip=(path/'trial.bin').read_bytes()
    log=(path/'enc.log').read_text(errors='replace');check=(path/'dec.log').read_text(errors='replace')
    assert ('D4A1'in log)==('D4A1'in check)==(side=='P1')
    h=re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',check)
    conv=lambda x:struct.unpack('>d',bytes.fromhex(x.zfill(16)))[0]
    matches=re.findall(r'^POC\s+(\d+)\s+.*?QP\s+(-?\d+)\s+\)\s+(\d+) bits .*?\[xY (\w+) xU (\w+) xV (\w+)\].*?\[MD5:([\w,]+)\]',log,re.M)
    a=[dict(case=k,method=side,poc=int(p),qp=int(q),bits=int(b),y=conv(y),u=conv(u),v=conv(v),md5=md)for p,q,b,y,u,v,md in matches]
    assert h==[x['md5']for x in a] and len(h)==3 and sum(x['bits']for x in a)==count(clip)
    save(path/'frames.csv',a)
    z=dict(case=k,method=side,bits=count(clip),kbps=count(clip)/50,y=stat.mean(x['y']for x in a),u=stat.mean(x['u']for x in a),v=stat.mean(x['v']for x in a),cpu=float(re.search(r'Total Time:\s*([\d.]+) sec',log)[1]),stream=sha(path/'trial.bin'),rec=sha(path/'out.yuv'),sps=sum(8*(len(x)+len(y))for x,y in nal(clip)if typ(y)==17),input=m['source'])
    (path/'result.json').write_text(json.dumps(z,indent=1));print(k,side,z['bits'],flush=True)
    return z
if __name__=='__main__':
    info=[verify(t)for t in layout]
    p=R/'locked.json'
    if p.exists():assert jsonfile(p)==info
    else:p.write_text(json.dumps(info,indent=1))
    if 'go'in sys.argv:
        with ThreadPoolExecutor(4)as pool:rows=list(pool.map(job,[(m,t)for m in info for t in ['Current','P1']]))
        save(R/'extra.csv',rows)
