from native import *
import tempfile,math
import ts_results_ledger as ledger
methods=['ref','old0','old1','old2','old3','prod1','prod2','prod3','prod0']
def getstream(name,k):
 return cases[k]['file'] if name in ('ref','old0','prod0')else R/'tapes'/(name+'_Original')/k/'test.bin'
def parse_frames(x):
 regex=r'^POC\s+(\d+)\s+LId:\s*\d+ TId:\s*(\d+)\s+\(\s*(\w+),\s*([IBP])-SLICE, QP\s+(-?\d+)\s+\)\s+(\d+) bits .*?\[xY (\w+) xU (\w+) xV (\w+)\].*?\[MD5:([0-9a-f,]+)\]'
 val=lambda s:struct.unpack('>d',bytes.fromhex(s.zfill(16)))[0]
 return [dict(poc=int(pc),tid=int(t),nal=nt,slice=ft,qp=int(q),bits=int(b),y=val(y),u=val(u),v=val(v),md5=md)for pc,t,nt,ft,q,b,y,u,v,md in re.findall(regex,x,re.M)]
def refinfo(k,z):
 src,md=checks(z);t=z['log'].read_text();n=z['n'];f=parse_frames(t)
 assert len(f)==n and sorted(x['poc']for x in f)==list(range(n))and [x['md5']for x in f]==md,(k,len(f),len(md))
 assert len(set((x['tid'],x['slice'])for x in f))>=2
 assert sum(x['bits']for x in f)==count(src)
 if z['cfg']=='RA':
    assert f[1]['poc']==32 and (f[1]['nal']=='CRA')==(z['ip']==32)and max(x['tid']for x in f)>=5
 t0=z['title'];seq=W/'cfg/per-sequence'/(t0+'.cfg')
 files=seq.read_text()
 def field(key):return re.search(r'^'+key+r'\s*:\s*(\S+)',files,re.M)[1]
 fps=int(field('FrameRate'));w=int(field('SourceWidth'));h=int(field('SourceHeight'))
 p=P.home()/'videos'/('classC'if t0=='BQMall'else'classE')/field('InputFile')
 frameSize=w*h*3//2
 with open(p,'rb')as fp:fp.seek(frameSize*z['start']);data=fp.read(n*frameSize)
 assert len(data)==n*frameSize
 raw=hashlib.sha256(data).hexdigest()
 config=W/'cfg'/('encoder_lowdelay_nx2High.cfg'if z['cfg']=='LB'else'encoder_randomaccess_nx2High.cfg')
 if z['kind']=='legacy':
    pre=load(E/'local'/k/'record.json');assert pre['raw']==raw and pre['input']==sha(z['file'])
 elif z['kind']=='RA_reference':
    a=load(z['file'].parent.parent/'ok.json')['signature']
    for fn,h0 in a['inputs'].items():
        if fn.endswith('.cfg'):
            q0=W/'cfg'/P(fn).relative_to(P(fn).parents[1]if P(fn).parent.name in ('per-sequence','per-class')else P(fn).parent)
            assert sha(q0)==h0
        elif fn.endswith('.yuv'):assert p==P(fn)and sha(p)==h0
 elif z['kind']=='readOnlyCurrent':
    assert load(z['file'].parent/'verify.json')['raw']==raw
 else:
    a=load(z['file'].parent/'plan.json')
    assert a['encoder']==load(Q/'frozen.json')['originalEncoder']and a['cfg']==sha(config)and a['seq']==sha(seq)
 scores={c:st.mean(r[c]for r in f)for c in 'yuv'}
 summary=re.findall(r'^\s*(\d+)\s+a\s+([.\d]+)\s+[.\d]+\s+[.\d]+\s+[.\d]+\s+[.\d]+\s+([a-f0-9]{16})\s+([a-f0-9]{16})\s+([a-f0-9]{16})',t,re.M)
 assert len(summary)==1,(k,len(summary))
 assert abs(float(summary[0][1])-count(src)*fps/(1000*n))<.00006
 for c,q in zip('yuv',summary[0][2:]):assert abs(scores[c]-struct.unpack('>d',bytes.fromhex(q))[0])<1.e-9
 return dict(raw=raw,config_sha=sha(config),seq_sha=sha(seq),fps=fps,w=w,h=h,log=sha(z['log']),source=z['digest'],ip=z['ip'],**scores),f
def verify(name,k,z):
 d=R/'verify'/name/k;d.mkdir(exist_ok=True,parents=True)
 dest=d/'complete.json';f=getstream(name,k);exe=app(name)/'DecoderApp'
 if dest.exists():
    v=load(dest);assert v['codec']==sha(exe)and v['stream']==sha(f)
    return v
 if name not in ('ref','old0','prod0'):
    a=trans(name,'Original',k,z)
    assert a['hash']==sha(f)and a['newbits']==count(f.read_bytes())
 else:a={}
 if name=='ref':
    prices,frames=refinfo(k,z);save(d/'frames.csv',frames)
 else:prices=load(R/'verify/ref'/k/'complete.json')['prices']
 h,md=checks(z)
 with tempfile.TemporaryDirectory(dir=d)as td:
    out=P(td)/'rec.yuv'
    with (d/'decode.log').open('wb')as log:
        cmd=[exe,'-b',f,'-o',out,'--OutputBitDepth=10','--SEIDecodedPictureHash=1','--UpscaledOutput=2']
        ret=subprocess.run(cmd,env=env(),cwd=td,stdout=log,stderr=log)
    text=(d/'decode.log').read_text(errors='replace');mark=identity(name,z['cfg']=='RA')
    hit=re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',text)
    assert ret.returncode==0 and hit==md,(name,k,text[-300:],len(hit),len(md))
    if mark:assert 'identity=0x'+mark in text,(name,k,text[:220])
    if name in ['prod1','prod3']:assert 'sampling=unified'in text
    assert out.stat().st_size==prices['w']*prices['h']*z['n']*3
    rec=sha(out)
 if name!='ref':assert rec==load(R/'verify/ref'/k/'complete.json')['rec']
 elif z['kind']in ('native','readOnlyCurrent'):assert rec==load(z['file'].parent/'done.json')['rec']
 if name=='prod2':assert f.read_bytes()==getstream('old2',k).read_bytes()
 if name in ('old1','old2','old3')and z['cfg']=='LB':
    hist=[q for q in rows(A/'verify/points.csv')if q['name']=='g'+name[-1]and q['case']==k] if (A/'verify/points.csv').exists()else[]
    if hist:assert hist[0]['sha256']==sha(f)
 info=dict(case=k,method=name,codec=sha(exe),stream=sha(f),rec=rec,md5=len(hit),bytes=f.stat().st_size,bits=count(f.read_bytes()),marker=mark,prices=prices)
 put(dest,info)
 print('checked',name,k,len(hit),info['bits'],flush=True)
 return info
if __name__=='__main__':
 assert sha(R/'fixed.zip')==load('freeze.json')['new']
 for k,z in cases.items():
    if z['role']=='test'and z['digest']:
        for name in sys.argv[1:]:verify(name,k,z)
