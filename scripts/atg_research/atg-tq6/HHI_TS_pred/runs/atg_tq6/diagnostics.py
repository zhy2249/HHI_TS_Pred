from verify6 import *
def detail(k):
 a=rawbank(k);x=f6(k);h=x['head'];s=x['start'];L=h[:,6];n=np.diff(s);q=x['q'];R=a['r'];d=a['d'];ids=a['i']
 z=pattern(a,k);mask=z[ids]
 # Statistics on the quotient plane, with out-of-fold policies frozen.
 def sums(v):return np.bincount(ids,v)
 wt=1/a['w'];wt0=a['w']
 sparse=[];example=None
 meansd=sums(d)/n
 for name,r in [('S1',R),('S2',d+a['v'])]:
    t=sums(r);c=r-(t/n)[ids];H=sums(c*c);G=sums(c*d)
    exact=c*(G/H.clip(min=1.e-20))[ids]
    mean=meansd[ids];y=exact+mean
    obs=a['target']-a['v']
    weightN=wt0*mask
    scale=lambda v:float(np.sum(v*weightN))
    hS=scale(y*y);gS=scale(y*obs)
    num,den,hdy,gn,sl=project(a,r,'pow',True);hn=project(a,r,'q8',True)[2]
    hh=hn.clip(min=1);p2=1<<np.floor(np.log2(hh)).astype(int)
    Q=p2*(1+(2*hh>=3*p2));assert (hdy==Q).all()
    approx=sl[ids]*c/256.+mean
    aq=rd(num,den)
    assert np.allclose(4*num/den,approx)
    clipping=(np.abs(256*gn/Q)>512)&(hn>0)
    valid=(~clipping)&(hn>0)&z
    assert np.all(np.abs((hn[valid]/Q[valid])-1)<=.50+1.e-12)
    assert np.all(abs(G*n-gn)<.001)and np.all(abs(H*n-hn)<.001)
    proj=lambda v:scale(v*(2*obs-v))
    sparse.append(dict(key=k,method=name,blocks=z.sum(),pixels=mask.sum(),A=hS,G=gS,optimal=gS/hS,constant_eq=proj(mean/4),projected_eq=proj(y/4),pow_eq=proj(approx/4),integer_eq=proj(np.clip(a['v']+aq,0,1023)-a['v']),zero_norm=int(np.sum(z&(hn==0))),saturated=int(np.sum(z&clipping)),max_slope=int(abs(sl[z]).max()),worst_rel=float(np.max(abs(hn[valid]/Q[valid]-1))),large_num=int(abs(num[mask]).max()),max_norm=int(hn[z].max())))
    if name=='S1':
        for j in np.where(z & (n==16) & (L>0)&(hn>0)&(~clipping))[0]:
            i=slice(s[j],s[j+1]);out=np.clip(a['v'][i]+aq[i],0,1023);gain=int(((a['v'][i]-a['target'][i])**2-(out-a['target'][i])**2).sum())
            if np.count_nonzero(aq[i])==0:continue
            example=dict(key=k,block=list(map(int,h[j,:9])),q=q[i].tolist(),residual=r[i].tolist(),d=d[i].tolist(),base=a['v'][i].tolist(),error=obs[i].tolist(),H=int(hn[j]),G=int(gn[j]),dyadic=int(Q[j]),slope=int(sl[j]),pulse=aq[i].tolist(),gain=gain)
            break
 gran=[]
 for i in np.where(z)[0]:
    key=h[i,:9];s0=int(s[i]);s1=int(s[i+1]);ptr=slice(s0,s1)
    assert q[s0+x['columns'][s0+L[i],6]]!=0
 blob=F/'cert';blob.mkdir(exist_ok=True)
 np.savez_compressed(blob/f'{k}.npz',counts=n[z].astype('u2'),headers=h[z,:9].astype('i2'),residual=R[mask].astype('i2'),d=d[mask].astype('i2'),base=a['v'][mask].astype('i2'),error=(a['target']-a['v'])[mask].astype('i2'),scale=wt0[s[z.nonzero()[0]]],w5=a['f5'][mask].astype('i2'))
 return sparse,example
def classify():
 summary=[];rows=[];examples=[]
 for k in dev+test:
    a,b=detail(k);rows.extend(a)
    if b:examples.append(b)
 for tag in ['S1','S2']:
    for scope,ks in [('dev',dev),('transfer',test)]:
        r=[v for v in rows if v['key']in ks and v['method']==tag]
        summary.append(dict(domain=scope,profile=tag,opt=sum(v['G']for v in r)/sum(v['A']for v in r),**{n:st.mean(float(v[n])for v in r)for n in ('constant_eq','projected_eq','pow_eq','integer_eq')}))
 write(F/'moments.csv',rows);write(F/'align.csv',summary);save(F/'examples.json',examples)
 print(examples[0]);print(summary)
if __name__=='__main__':classify()
