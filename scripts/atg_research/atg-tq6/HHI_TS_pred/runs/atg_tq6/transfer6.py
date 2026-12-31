from native6 import *
from reduce import deploy
lp.case=case
def run(pair):
 n,k=pair;a=case(k);N=a['width']*a['height'];app=(deploy if n==1 else root6(2))/'bin/release';cfg=app.parents[1]/'cfg'
 d=F/f'holdout/S{n}/{k}';d.mkdir(exist_ok=True,parents=True)
 if n==0:
    v=d/'dec.yuv';codec.decoded(ref,a['stream'],d,a['hashes'],'current',v)
    assert sha(v)==sha(wdir(k,0)/'rec.yuv')
    stream=a['stream'];tag='Current'
 else:
    cmd=list(map(str,[app/'EncoderApp','-c',cfg/'encoder_lowdelay_nx2High.cfg','-c',cfg/f"per-sequence/{a['title']}.cfg",'-i',a['src'],'-fs',a['offset'],'-f',3,'-q',32,'--TemporalSubsampleRatio=1','--PrintHexPSNR=1','--SEIDecodedPictureHash=1','--OutputBitDepth=10','-b','loop.bin','-o','enc.yuv']))
    assert all(sha(cmd[j])==sha(U/P(cmd[j]).relative_to(cfg.parent))for j in (2,4))
    plan=dict(cmd=cmd,encoder=sha(cmd[0]),decoder=sha(app/'DecoderApp'),anchor=sha(a['stream']),freeze=sha('freeze.md'))
    if not (d/'done.json').is_file():
        save(d/'plan.json',plan)
        print(time.ctime(),k,n,'start',flush=True)
        with (d/'encode.log').open('wb')as fp:subprocess.run(cmd,env=old.env(),cwd=d,stdout=fp,stderr=fp,check=True)
        save(d/'done.json',plan)
    assert plan==load(d/'done.json')
    text=(d/'encode.log').read_text()
    assert stamp(n)in text and 'Total Time:' in text
    md=re.findall(r'\[MD5:([a-f0-9,]+)\]',text);assert len(md)==3
    stream=d/'loop.bin';v=d/'dec.yuv'
    out=codec.decoded(app/'DecoderApp',stream,d,md,'decoded',v)
    assert stamp(n)in out and sha(v)==sha(d/'enc.yuv')
    assert first(a['stream'].read_bytes())==first(stream.read_bytes())
    assert (F/f'shadow/{k}/Y{n}.i16').read_bytes()[:2*N]==v.read_bytes()[:2*N]
    tag='S'+str(n)
 l=old.count(stream.read_bytes());avg=lp.metrics(k,v).mean(0)
 if n:
    summary=re.findall(r'^\s*3\s+a\s+([.\d]+)\s+([.\d]+)\s+([.\d]+)\s+([.\d]+)',text,re.M)
    assert len(summary)==1 and np.max(np.abs(np.asarray(summary[0],float)-[l*a['fps']/3000,*avg]))<.00006
 else:assert l==bits(k)
 row=dict(sequence=a['title'],start=a['offset'],frames=3,qp=32,profile=tag,bits=l,rate_kbps=l*a['fps']/3000,Y=avg[0],U=avg[1],V=avg[2],md5=3,firstVCL=True,stream_sha=sha(stream),yuv_sha=sha(v))
 save(d/'receipt.json',row);print(k,n,l,avg,flush=True);return row
if __name__=='__main__':
 with cf.ThreadPoolExecutor(4)as pool: rows=list(pool.map(run,[(n,k) for n in [1,2,0]for k in test]))
 out=[]
 for a in rows[:2]:
    b=next(b for b in rows[2:4]if a['sequence']==b['sequence'])
    out.append(dict(sequence=a['sequence'],ref='S2',profile='S1',rate_pct=(a['bits']/b['bits']-1)*100,**{'d'+c:a[c]-b[c]for c in 'YUV'}))
 print(out,flush=True);write(F/'transfer.csv',rows);write(F/'transfer_compare.csv',out)
