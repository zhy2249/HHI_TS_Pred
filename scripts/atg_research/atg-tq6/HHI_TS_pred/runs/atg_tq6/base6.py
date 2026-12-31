from pathlib import Path as Path
F=Path(__file__).resolve().parent; W6=F.parents[1]
from surface import full
from events import events
from recombine import synthesis,measure
from carriers import directions
from base import *
from functools import lru_cache
T5=U.parent
solo=V.parent/'tq5_solo'
def meta(k):return load(wdir(k,0)/'meta.json')
def bits(k):return meta(k)['bits']
@lru_cache(2)
def f6(k):
 x=full(k)
 z=events(k)
 grid=list(word(k));h=np.array([q for q,b in grid]);b=np.concatenate([b for q,b in grid])
 start=np.r_[0,np.cumsum(h[:,3]*h[:,4])]
 assert len(b)==len(x['q'])and (x['q']==b[:,3]).all()
 state=np.full(len(b),-1)
 for i,(a,v) in enumerate(grid):
    ids=v[:,6];stt=0
    for j in range(a[6],-1,-1):
        ii=start[i]+ids[j];state[ii]=stt
        stt=((stt&1)<<1)^((stt>>1)^(int(b[ii,3])&1))
 i=start[z['bid']]+z['r'];assert (state[i]==z['st']).all()
 return dict(x,head=h,columns=b,start=start,state=state)
def freq(k):
 x=f6(k);h=x['head'];b=x['columns'];ix=x['idx']; a=np.abs(x['q']);nz=a!=0
 w=x['w']*100/bits(k);D=x['d'].astype(float);E=x['e'].astype(float);H=w*D*D;G=w*E*D
 sig=x['sraw'];gt=x['graw'];o=x['O'];m=x['M'];step=x['step'];j=x['j'];level=np.maximum(2*a-(x['state']&1),0)
 s=np.sign(x['q']);p=x['state'];h0=h[:,3]*h[:,4];n=h[:,7]; width=h[ix,3]
 col=np.arange(len(ix))-x['start'][ix];diag=col%width+col//width
 norm=step.clip(min=1);l=x['L'];reg=(sig>=0)|(gt>=0)
 feats={
 'presence':nz*1,'axis':(diag>=4)*1+(j==0)*2,'tail':(j<=l)*1,'span':(j>=l-1)*1,'last':(j==l)*1,'mode':np.minimum(h[ix,15],10),
 'cabac_exposed':reg*1,'preSig':sig//128+1,'postSig':x['sw1']//128+1,'gtRaw':gt//128+1,'gtJ3':x['gj3']//128+1,
 'occ':o+1,'mass':np.minimum(m+1,8),'DQ':p+1,'phase':(p&1),
 'stored_level':np.minimum(a,4),'dequant_idx':np.minimum(level,7),
 'absD':np.minimum(np.floor(16*np.abs(D)/norm).astype(int),7),
 'signedD':np.clip(np.floor(16*s*D/norm).astype(int),-4,5)+4,
 'sgnMatch':1+np.sign(D*s).astype(int),'hasDC':(b[x['start'][ix],3]!=0)*1,
 'density':np.minimum((16*n[ix]//h0[ix]),4),'rare':(n[ix]==1)*1,'POC':h[ix,0],
 'absval':np.minimum((abs(b[:,4])/norm).astype(int),6),
 'position':np.minimum(j//4,5),
 'corr_gt':np.where(gt>=0,np.sign(x['gj3']-gt)+2,0),'corr_sig':np.where(sig>=0,np.sign(x['sw1']-sig)+2,0),
 }
 return feats,H,G,nz*1
def px(k):
 x=f6(k);z=directions(k);b=x['columns'];h=x['head'];idx=x['idx'];assert np.array_equal(idx,z['ids'])
 d=z['db'].astype(float);r=z['r'].astype(float);a=z['al'].astype(float)
 w=100/bits(k)/z['lam'];H=w*d*d;G=w*d*z['e']
 n=h[idx,7];sz=h[idx,3]*h[idx,4];col=np.arange(len(idx))-x['start'][idx]
 s=np.minimum(6,np.floor(np.abs(r)/np.sqrt(z['lam'])).astype(int))
 dx=np.minimum(7,np.abs(d).astype(int));sgn=np.sign(d*r).astype(int)+1
 feats={'constant':sgn*0,'agree':sgn,'quant':s,'r_class':sgn*7+s,'signed':np.clip((np.sign(d)*r*2/np.sqrt(z['lam'])).astype(int),-6,6)+6,'absD':dx,'alpha':np.sign(a*d).astype(int)+1,'gate':np.sign(d*r).astype(int)+1+3*dx,'density':np.minimum(4,16*n//sz),'intra':h[idx,8],'first':h[idx,0],'zero':(n==1)*1,'type':h[idx,15],'side':((col%h[idx,3]==0)|(col<h[idx,3]))*1}
 return feats,H,G,sgn*0
def analyze(fun,keys,tag):
 rows=[]
 for k in keys:
    feats,H,G,nz=fun(k)
    for name,label in feats.items():
        z=label+32*nz
        g=np.bincount(z,G);w=np.bincount(z,H);n=np.bincount(z)
        for j in np.where(n>0)[0]:rows.append(dict(clip=k,feat=name,group=j,n=n[j],G=g[j],H=w[j]))
 write(F/f'{tag}_cells.csv',rows)
 summary=[]
 for name in feats:
    a=np.zeros((len(keys),128,2))
    for r in rows:
        if r['feat']==name:a[keys.index(r['clip']),r['group']]=[r['G'],r['H']]
    g,h=a[:,:,0],a[:,:,1]
    allv=g.sum(0)/(h.sum(0)+.0001)
    cv=[]
    for j,k in enumerate(keys):
        train=np.arange(len(keys))//2!=j//2
        gain=g[train].sum(0)/(h[train].sum(0)+.0001)
        cv.append(float(((2*g[j]-h[j]*gain)*gain).sum()))
    full0=np.mean((2*g@allv)-h@(allv*allv))
    summary.append(dict(signal=name,full=full0,cv=st.mean(cv),mincv=min(cv),**dict(zip(keys,cv))))
 write(F/f'{tag}_summary.csv',summary)
 for r in sorted(summary,key=lambda m:-m['cv']):print(r['signal'],'%.4f %.4f min %.4f'%(r['full'],r['cv'],r['mincv']))
if __name__=='__main__':
 analyze(freq,dev,'freq');analyze(px,dev,'px')
