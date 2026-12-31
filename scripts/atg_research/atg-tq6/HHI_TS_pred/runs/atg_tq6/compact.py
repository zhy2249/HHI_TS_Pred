from planes import *
def basis_vectors(k,z):
 ids=z['i'];h=z['h'];L=h[:,6];w=h[:,3];v=h[:,4];N=w*v;start=np.cumsum(N)-N
 q=f6(k)['q'];t=q[start].astype(np.int64)
 coef=lambda j:np.where(L>=j,q[start+f6(k)['columns'][start+j,6]],0)
 n1=coef(1);n2=coef(2);n3=coef(3)
 y0=np.arange(len(ids))-start[ids];x=y0%w[ids];y=y0//w[ids]
 # first scan AC lies along y. Normalize linear direction by axis extent.
 wx=(32//w[ids])*(w[ids]-1-2*x);wy=(32//v[ids])*(v[ids]-1-2*y)
 yield 'ALF',z['r']
 yield 'column',wy
 yield 'row',wx
 yield 'constant',wx*0
 yield 'split',np.where(wy<0,-1,1)
 yield 'largest',np.where((np.abs(n1)>=np.abs(n2))[ids],wy,wx)
 yield 'ac',wy*np.sign(n1[ids])+wx*np.sign(n2[ids])
 yield 'mix',wy*np.clip(n1[ids],-8,8)+wx*np.clip(n2[ids],-8,8)
 # Magnitude-weighted 1st and 2nd harmonics from coordinates alone.
 shape=(wy*wy-340)//20
 yield 'curve',wy*np.clip(n1[ids],-8,8)+wx*np.clip(n2[ids],-8,8)+shape*np.clip(n3[ids],-8,8)
 # Unfiltered luma proxy and final image proxy require no knowledge of ALF residual.
 yield 'base',(z['v']+z['d'])
 yield 'filtered',z['v']
def project(z,r,method='q8',debug=False):
 ids=z['i'];h=z['h'];N=h[:,3]*h[:,4];d=z['d']
 total=lambda a:np.bincount(ids,a).astype(np.int64)
 b=total(d);t=total(r);H=N*total(r*r)-t*t;G=N*total(r*d)-b*t
 assert np.min(H)>=0
 # Q8 slope in [-2,2]. The ratio is the only per-block non-power-of-two divider.
 if method=='pow':
    a=1<<np.floor(np.log2(H.clip(min=1))).astype('i8')
    H=a*(1+(2*H>=3*a))
 if method=='coarse':
    c=rd(8*G,H.clip(min=1)).clip(-16,16)*32
 else:
    c=rd(256*G,H.clip(min=1)).clip(-512,512)
 m=N[ids]
 num=(256*b-c*t)[ids]+m*c[ids]*r
 if debug:return num,1024*m,H,G,c
 return rd(num,1024*m)
def select(k):
 z=rawbank(k);h=z['h'];ids=z['i'];e=z['target']-z['v'];v=z['v']
 def measured(delta):
    d=np.clip(v+delta,0,1023)-v;gain=np.bincount(ids,d*(2*e-d)*z['w'])
    return gain
 a={k:v for k,v in dict(np.load(F/f'ctrl_{k}.npz')).items()if k in ('s','p','b','o','nz','pass','R','P')}
 for name,r in basis_vectors(k,z):a[name]=measured(project(z,r))
 for method in ['coarse','pow']:a[method]=measured(project(z,z['r'],method))
 np.savez(F/f'compact_{k}.npz',**a)
 return a
def decisions(keys):
 result=[];a0=[select(k)for k in keys]
 for key,a in zip(keys,a0):
    d=t(key);n=d['n'];L=d['L'];K=d['K'];cost=d['C']
    for cut in (1,2,4,8):
        low=L<cut
        for m,value in a.items():
            row=dict(clip=key,cut=cut,action=m,blocks=int(low.sum()),pixels=int(n[low].sum()),work=float(cost[low].sum()/cost.sum()),part=value[low].sum(),combined=value[low].sum()+a['b'][~low].sum(),full=a['b'].sum(),old=a['s'].sum())
            result.append(row)
 write(F/'compact.csv',result)
 for m in a0[0]:
    b=[r for r in result if r['action']==m];x=[r for r in b if r['cut']==4]
    print(m,*['%.5f'%st.mean(r['combined']for r in b if r['cut']==u)for u in (1,2,4,8)],'sparse',*['%.4f'%r['part']for r in x])
if __name__=='__main__':decisions(dev)
