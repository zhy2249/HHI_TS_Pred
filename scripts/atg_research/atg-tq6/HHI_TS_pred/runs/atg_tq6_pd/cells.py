from aggregate import *
from space import pc,D,sweep,rotation,steps
step=steps[0]
def price(t,m):
 return (t-step*m)**2+2+2*np.floor(np.log2(m))
def fixed(t):
 n=np.maximum(np.floor(t/step),2.)
 return np.minimum(t*t,np.minimum(price(t,n),price(t,n+1)))
def fit(t,h):
 # All candidates outside the first level are fixed. Only intervals of a winning first level matter.
 a0=math.sqrt(2.);a1=step*1.5
 y=h>2
 v=t[y];d=np.sqrt(h[y]-2)
 l=np.maximum(a0,v-d);r=np.minimum(a1,v+d)
 ix=r>l
 if not np.any(ix):return step
 v=v[ix];l=l[ix];r=r[ix];p=np.r_[l,r,a1]
 cnt=np.r_[np.ones(len(v)), -np.ones(len(v)),0]
 t0=np.r_[v,v,0.];w=h[y][ix]-2-v*v
 z=np.r_[w,-w,0.]
 order=np.argsort(p,kind='stable')
 x=p[order];N=np.cumsum(cnt[order]);G=np.cumsum((cnt*t0)[order]);C=np.cumsum(z[order])
 a=np.clip(G/np.maximum(1,N),x,np.r_[x[1:],a1]);f=C+a*(2*G-a*N)
 j=np.argmax(f);assert abs(np.maximum(0,h-2-(t-a[j])**2).sum()-f[j])<1e-5
 return a[j]
def dataset(key,guide):
 a=[]
 for num,(q,b,_,_)in enumerate(blocks(key)):
    if q[8] or q[12]:continue
    w,h=q[3:5];s=math.sqrt(lam0(q))
    def mat(v):return v.reshape(h,w).astype(float)
    p=mat(b[:,1])
    g=(mat(b[:,4]-b[:,5])/16 if guide=='pair'else pc(p))/s
    if np.ptp(g)<=1e-9:continue
    d=D(g);d[0]=0;norm=np.linalg.norm(d)
    unit=d/norm;i,c,si,u,sg=sweep(unit)
    x=D((mat(b[:,0])-p)/s);x[0]=0
    y=rotation(x,i,c,si,u,sg)
    j=np.arange(1,w*h)
    v=np.where(j==i,norm,0)
    low=(j%w+j//w)<4
    a.append(np.column_stack([np.abs(x[1:]),np.abs(y[1:]),low,abs(d[1:])>=1,v>=1,np.full(len(j),norm**2>=w*h),np.full(len(j),q[15]==0 and q[16]==0 and not q[11]),np.full(len(j),q[0]),np.full(len(j),num)]))
 return np.vstack(a)
def coeff(x,ty,mod):
 f,v,b=x[:,2].astype(int),x[:,3+ty].astype(int),x[:,5].astype(int)
 return {'shared':0*f,'freq':f,'power':v,'block':b,'freq+power':2*f+v,'freq+block':2*f+b}[mod]
def loss(t,h,a):
 return np.minimum(h, (t-a)**2+2)
def compare():
 records=[];weights=[];byframe=[]
 for guide in ['pair','gradient']:
    x,y=[dataset(k,guide)for k in long]
    for key,inp,out in [(long[0],y,x),(long[1],x,y)]:
        for pop in ['DCT2','all']:
            I,J=[u[u[:,6]==1] if pop=='DCT2'else u for u in (inp,out)]
            mult=100/label(key)['bits']
            base=loss(J[:,0],fixed(J[:,0]),step);comp={}
            for ty in [0,1]:
                r=I[:,ty];t=J[:,ty];P=fixed(r);Q=fixed(t)
                for mod in ['standard','shared','freq','power','block','freq+power','freq+block']:
                    f=np.full(len(t),step)
                    if mod!='standard':
                        a=coeff(I,ty,mod);b=coeff(J,ty,mod)
                        for idx in sorted(set(b)):
                            m=a==idx;l=b==idx
                            v=fit(r[m],P[m]);f[l]=v
                            weights.append(dict(**label(key),guide=guide,pop=pop,rotation=ty,condition=mod,bin=idx,ntrain=m.sum(),ntest=l.sum(),A=v))
                    L=loss(t,Q,f);comp[(ty,mod)]=L
                    diff=base-L
                    r0=dict(**label(key),guide=guide,pop=pop,rotation=ty,condition=mod,N=len(t),units=len(set(J[:,8])),gain=mult*diff.sum(),over_shared=mult*(comp.get((ty,'shared'),L)-L).sum(),over_freq=mult*(comp.get((ty,'freq'),L)-L).sum(),over_native_basis=mult*(comp[0,mod]-L).sum())
                    records.append(r0)
                    if mod=='freq+power':
                        idx=J[:,7].astype(int)
                        for p,ql in enumerate(np.bincount(idx,comp[ty,'freq']-L)):
                            byframe.append(dict(**label(key),guide=guide,pop=pop,rotation=ty,poc=p,over_freq=mult*ql))
            # Consistency of two independent formulations of the same rate proxy.
            stored=next(z for z in csvread('cost.csv')if z['title']==label(key)['title']and z['kind']==('pair'if guide=='pair'else'tangent') and z['scope']==('all'if pop=='all'else'dct'))
            assert abs((base-comp[1,'standard']).sum()*mult-float(stored['paid']))<1e-8
 write('quant.csv',records);write('qweights.csv',weights);write('qframes.csv',byframe)
 for r in records:
    if not r['rotation'] and r['pop']=='DCT2':print(r['title'][:4],r['guide'][:3],r['condition'],*['%+.5f'%r[t]for t in ['gain','over_shared','over_freq']])
if __name__=='__main__':compare()
