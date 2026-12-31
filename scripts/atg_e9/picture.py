"""Spatial reconstruction experiment. Evaluate actual 10-bit samples against unmodified HHI references."""
from foundation import *
import numpy as np,math
from price9 import data,rates9
def planes(tag,key,p):
    _,title,start,length,q=key.split('_');n=int(length[1:])
    stream=p/'input.bin'
    if tag=='classB':reco=b8/'native'/key/'v0/rec.yuv'
    elif tag=='main':reco=r8/'native'/key/'v7/rec.yuv'
    else:reco=r/'yuv'/(key+'.yuv')
    if not reco.exists():raise ValueError('no reconstruction '+key)
    cfg=(w/f'cfg/per-sequence/{title}.cfg').read_text()
    val=lambda k:re.search('^'+k+r'\s*:\s*(\S+)',cfg,re.M)[1]
    H,W,bd=map(int,[val('SourceHeight'),val('SourceWidth'),val('InputBitDepth')])
    assert bd in (8,10)
    src=next((Path.home()/'videos').glob('class*/'+val('InputFile')))
    samples=W*H*3//2
    assert reco.stat().st_size==samples*n*2
    fixed=np.memmap(reco,dtype='<u2',mode='r',shape=(n,samples))
    original=np.memmap(src,dtype='u1' if bd==8 else '<u2',mode='r',shape=(n,samples),offset=int(start[1:])*samples*(2 if bd>8 else 1))
    _,_,fps,ps=data(tag,key,n,p)
    for j,c in enumerate('yuv'):
        h,w0=(H,W)if not j else (H//2,W//2)
        k0=[0,H*W,H*W*5//4][j];k1=k0+h*w0
        raw=original[:,k0:k1].reshape(n,h,w0).astype(np.int16)<<(10-bd)
        a=fixed[:,k0:k1].reshape(n,h,w0).astype(np.int16)
        mse=np.mean((raw-a).astype(np.float64)**2,axis=(1,2))
        y=np.mean(10*np.log10(1020**2/mse))
        assert abs(y-ps[j])<1e-8,(key,j,y,ps)
        yield c,fps,raw,a
def transformed(raw,a,prev):
    y=(raw-a).ravel().astype(float)
    mse=y@y
    x=np.pad(a,2,mode='edge')
    L=x[2:-2,1:-3]-a;U=x[1:-3,2:-2]-a;R=x[2:-2,3:-1]-a;D=x[3:-1,2:-2]-a
    lx=L+R;ly=U+D
    diag=x[1:-3,1:-3]+x[1:-3,3:-1]+x[3:-1,1:-3]+x[3:-1,3:-1]-4*a
    xx=x[2:-2,:-4]+x[2:-2,4:]-2*a;yy=x[:-4,2:-2]+x[4:,2:-2]-2*a
    hp=lx+ly; span=abs(L)+abs(R)+abs(U)+abs(D)
    block=sum(np.clip(z,-8,8) for z in (L,U,R,D))
    mid=np.minimum(np.maximum(L,R),np.maximum(U,D))
    low=np.maximum(np.minimum(L,R),np.minimum(U,D))
    median=np.maximum(low,0)+np.minimum(mid,0)
    diff=prev-a if prev is not None else 0*a
    feats=[lx,ly,diag,xx,yy,block,median,np.clip(hp,-32,32),
           np.clip(diff,-12,12),np.clip(diff,-64,64)]
    if prev is None:feats=feats[:8]
    z=np.array(feats,dtype=np.float32).reshape(len(feats),-1)
    # Uniform per-frame encoder fit. Stream costs are evaluated separately.
    G=z@z.T;h=z@y.astype('f');weights=np.linalg.solve(G+64*np.eye(len(h)),h)
    perf={}
    for k,limit in [('simple',3),('spatial',8),('all',len(h))]:
        v=np.linalg.solve(G[:limit,:limit]+64*np.eye(limit),h[:limit])
        v=np.clip(np.rint(v*256),-128,127).astype(int)
        delta=np.floor((v.astype('f')@z[:limit]+128)/256)
        d=np.clip(a.ravel()+delta,0,1023)-a.ravel()
        improved=(y-d)@(y-d)
        perf[k]=10*math.log10(mse/improved)
    for field,ids in [('mod4',a%4),('luma',a>>4),('joint',(a>>5)*8+np.minimum(7,span>>3)),
                ('hp',np.minimum(31,np.maximum(0,(hp+64)>>2))),('temporal',np.minimum(31,np.maximum(0,(diff+32)>>1)))]:
        ix=ids.ravel()
        g=np.bincount(ix,weights=y);den=np.bincount(ix)
        offset=np.round(g/(den+1))
        d=np.clip(a.ravel()+offset[ix],0,1023)-a.ravel()
        perf[field]=10*math.log10(mse/((y-d)@(y-d)))
    return perf
def screen():
    outputs=[]
    for tag,k,n,p in cases():
        if tag not in ('main','classB'):continue
        for ch,fps,source,reco in planes(tag,k,p):
            for i in range(n):
                gains=transformed(source[i],reco[i],reco[i-1] if i>0 else None)
                outputs.append(dict(scope=tag,case=k,plane=ch,i=i,**gains))
        save(r/'spatial.csv',outputs)
        print(k,'ok',flush=True)
if __name__=='__main__':screen()

