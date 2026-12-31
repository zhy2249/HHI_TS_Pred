"""Development-only first-order projections on unmodified HHI decisions."""
from pathlib import Path
import numpy as np
from collections import Counter
import sys
import re
import argparse
# Keep whole sequences out of training, and separate overlapping windows.
DEV=('BasketballDrill_s192_q','KristenAndSara_s256_q','PartyScene_s96_q','Johnny_s')
HOLD=('BQMall_s256_q','FourPeople_s352_q','RaceHorsesC_s128_q')
dtype=np.dtype([('c','<u2'),('s','<u2'),('r','<u2'),('l','u1'),('y','u1')])

def choose(name):
    if name.startswith(DEV) and '_f64' not in name:return 0
    if name.startswith(HOLD) and '_f64' not in name:return 1
    return 2

def assemble(indir,split):
    obs=[]
    denominator=0
    for sub in sorted(indir.iterdir()):
        if choose(sub.name)!=split:continue
        lines=(sub/'decode.log').read_text().splitlines()
        frames=[tuple(map(int,match)) for l in lines if (g:=re.findall(r'^POC\s+(\d+).*?TId:\s*(\d+).*?QP\s+(\d+)',l)) for match in g]
        for i,(poc,tid,qp) in enumerate(frames):
            denominator+=8*(sub/f'{poc}.rbsp').stat().st_size
            raw=np.fromfile(sub/f'{poc}.ev',dtype)
            c=raw['c']
            u=np.where(c<65534)[0]
            if not len(u):continue
            x=raw[u]
            v=np.zeros((len(u),10),dtype=np.int32)
            v[:,0]=x['c'];v[:,1]=x['s'];v[:,2]=x['y']
            v[:,3]=tid;v[:,4]=qp;v[:,5]=int(poc==0)
            v[1:,6]=x['c'][:-1]
            v[1:,7]=x['s'][:-1]
            v[1:,8]=x['y'][:-1]
            v[1:,9]=np.minimum(3,u[1:]-u[:-1]-1)
            obs.append(v)
    return np.concatenate(obs),denominator

def model(z):
    c,s,y,t,q,i,pc,ps,py,gap=z.T
    prob=(2*s+1)/65536
    # union of sufficient rows for ideal lookup-table fitting
    r=np.where(ps<16384,ps,32767-ps)
    return dict(c=c,p=prob,y=y,i=i,keys=[
        ('ctx',c),('ctx_T',c*8+t),('ctx_QP',c*8+np.clip(q//6,0,7)),
        ('state9',s>>6),('ctx_row8',c*8+(s>>12)),('ctx_previous',c*2+py),
        ('ctx_gap',c*4+gap),('ctx_prev_event',c*8192+pc*4+2*py+np.minimum(gap,1)),
        ('ctx_prev_surprise',c*8+(ps>>13)+4*py),
        ('ctx_prev_rank',c*8+(np.where(py==1,ps,32767-ps)>>12)),
        ('ctx_near',c*10+2*np.select([c==pc,np.abs(c-pc)<4,np.abs(c-pc)<20,gap!=0],[0,1,2,3],4)+py),
    ])

def loss(p,y):return -np.log2(np.where(y==1,p,1-p))
def run(root):
    for group in (0,1):
        w,b=assemble(root/'windows',group)
        print(group,len(w),b)
        z=model(w)
        if group==0:dev=z;devbits=b
        else:hold=z;holdbits=b
    for (name,u),(_,v) in zip(dev['keys'],hold['keys']):
        mx=max(u.max(),v.max())+1
        p=dev['p'];y=dev['y']
        grad=np.bincount(u,y-p,minlength=mx)
        hess=np.bincount(u,p*(1-p),minlength=mx)
        price=np.clip(grad/(hess+20),-1.,1.)
        val=[]
        for z,bits,key in [(dev,devbits,u),(hold,holdbits,v)]:
            p=z['p']; y=z['y']
            mod=p/(p+(1.-p)*np.exp(-price[key]))
            diff=loss(mod,y)-loss(p,y)
            val.append((round(diff.sum()/bits*100,4),round(diff[z['i']==0].sum()/bits*100,4)))
        print(name,val,'rows',np.count_nonzero(hess),flush=True)
        if name=='ctx_prev_event':
            for rank,delta in [(np.argsort(-grad**2/(hess+20)),grad)]:
                for k in rank[:15]:
                    print(k//8192,k%8192//4,k%4,hess[k].round(1),price[k].round(3))
if __name__=='__main__':run(Path(sys.argv[1]))
