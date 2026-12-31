from folds import *
import struct
def parse_frames(x):
 regex=r'^POC\s+(\d+)\s+LId:\s*\d+ TId:\s*(\d+)\s+\(\s*(\w+),\s*([IBP])-SLICE, QP\s+(-?\d+)\s+\)\s+(\d+) bits .*?\[xY (\w+) xU (\w+) xV (\w+)\].*?\[MD5:([0-9a-f,]+)\]'
 val=lambda s:struct.unpack('>d',bytes.fromhex(s.zfill(16)))[0]
 return [dict(poc=int(pc),tid=int(t),nal=nt,slice=ft,qp=int(q),bits=int(b),y=val(y),u=val(u),v=val(v),md5=md)for pc,t,nt,ft,q,b,y,u,v,md in re.findall(regex,x,re.M)]
def prices(k,z):
 src,md=old.checks(z);t=z['log'].read_text();n=z['n'];f=parse_frames(t)
 assert len(f)==n and sorted(x['poc']for x in f)==list(range(n))and [x['md5']for x in f]==md,(k,len(f),len(md))
 assert 'SignPred:4'in t and len(set((x['tid'],x['slice'])for x in f))>=2,k
 assert sum(x['bits']for x in f)==old.count(src)
 if z['cfg']=='RA':
    assert f[1]['poc']==32 and (f[1]['nal']=='CRA')==(z['ip']==32)and max(x['tid']for x in f)>=5,(k,f[1]['nal'])
 t0=z['title'];seq=W/'cfg/per-sequence'/(t0+'.cfg')
 files=seq.read_text()
 def field(key):return re.search(r'^'+key+r'\s*:\s*(\S+)',files,re.M)[1]
 fps=int(field('FrameRate'));w=int(field('SourceWidth'));h=int(field('SourceHeight'))
 p=P.home()/'videos'/('class'+z['cl'])/field('InputFile')
 frameSize=w*h*3//2
 with open(p,'rb')as fp:fp.seek(frameSize*z['start']);chunk=fp.read(n*frameSize)
 assert len(chunk)==n*frameSize
 raw=hashlib.sha256(chunk).hexdigest()
 config=W/'cfg'/('encoder_lowdelay_nx2High.cfg'if z['cfg']=='LB'else'encoder_randomaccess_nx2High.cfg')
 extra=''
 if z['kind']=='legacy':
    pre=load(old.E/'local'/k/'record.json');assert pre['raw']==raw and pre['input']==sha(z['file'])
 elif z['kind']=='RA_reference':
    a=load(z['file'].parent.parent/'ok.json')['signature']
    assert a['tree']=='6d0082bf83a83b4e286d80cffacb7cd1a6adaa93' and '--TemporalSubsampleRatio=1'in a['flags']
    for fn,h0 in a['inputs'].items():
        if fn.endswith('.cfg'):
            q0=W/'cfg'/P(fn).relative_to(P(fn).parents[1]if P(fn).parent.name in ('per-sequence','per-class')else P(fn).parent)
            assert sha(q0)==h0,(k,fn)
            if 'per-class'in fn:extra=h0
        elif fn.endswith('.yuv'):assert p==P(fn) and digest(p)==h0
 elif z['kind']=='readOnlyCurrent':
    assert load(z['file'].parent/'verify.json')['raw']==raw
 else:
    a=load(z['file'].parent/'plan.json')
    assert a['encoder']==load(old.Q/'frozen.json')['originalEncoder']and a['cfg']==sha(config)and a['seq']==sha(seq)
 scores={c:st.mean(r[c]for r in f)for c in 'yuv'}
 summary=re.findall(r'^\s*(\d+)\s+a\s+([.\d]+)\s+[.\d]+\s+[.\d]+\s+[.\d]+\s+[.\d]+\s+([a-f0-9]{16})\s+([a-f0-9]{16})\s+([a-f0-9]{16})',t,re.M)
 assert len(summary)==1,(k,len(summary))
 assert abs(float(summary[0][1])-old.count(src)*fps/(1000*n))<.00006
 for c,q in zip('yuv',summary[0][2:]):assert abs(scores[c]-struct.unpack('>d',bytes.fromhex(q))[0])<1.e-9
 return dict(raw=raw,config_sha=sha(config),seq_sha=sha(seq),class_sha=extra,fps=fps,w=w,h=h,log=sha(z['log']),source=z['digest'],ip=z['ip'],**scores)
lbrec={i['case']:i for i in csvread(W/'docs/experiments/results/atg_e10_20261217/A0/A0_decoded.csv') if i['method']=='Current'}
def independent(k):
 locked()
 z=data[k];out=F/'anchors'/k;dest=out/'done.json'
 if dest.is_file():
    a=load(dest);assert a['stream']==sha(z['file'])and a['codec']==sha(refdec);return a
 a=prices(k,z);src,md=old.checks(z);out.mkdir(exist_ok=True,parents=True)
 with tempfile.TemporaryDirectory(dir=out)as d:
    target=P(d)/'decoded.yuv'
    codec.decoded(refdec,z['file'],out,md,'decoder',target)
    assert target.stat().st_size==a['w']*a['h']*3*z['n']
    rec=sha(target)
 check=X/f'verify/ref/{k}/complete.json'
 if check.exists():
    hist=load(check)
    assert hist['rec']==rec and hist['bits']==old.count(src) and all(v==a[key] for key,v in hist['prices'].items()),k
 if z['kind']=='legacy':assert lbrec[k]['samples']==lbrec[k]['current']==rec and lbrec[k]['input']==z['digest'],k
 q=dict(case=k,codec=sha(refdec),stream=sha(z['file']),rec=rec,md5=len(md),bytes=len(src),bits=old.count(src),sps=sum(old.typ(u)==17 for _,u in old.nal(src)),**a)
 assert q['sps']==(2 if z['ip']==32 and z['cfg']=='RA'else 1)
 save(dest,q)
 print('anchor verified',k,q['bits'],flush=True)
 return q
if __name__=='__main__':
 with cf.ThreadPoolExecutor(3)as pool:result=list(pool.map(independent,data))
 write(F/'anchors.csv',result)
