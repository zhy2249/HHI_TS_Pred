from aggregate import *
from space import steps,risk,pc,D,I,sweep,confidence
def plane_part(x,z,u):
 i,c,s,t,sg=sweep(u)
 return sg*x[i],x@t,c,s
def make(k):
 rows=[]
 for i,(q,b,pos,cost)in enumerate(blocks(k)):
    if q[8] or q[12]:continue
    w,h=q[3:5];N=w*h;s=math.sqrt(lam0(q));sh=lambda x:x.reshape(h,w).astype(float)
    pred=sh(b[:,1]);x=D((sh(b[:,0])-pred)/s);z=D(sh(b[:,2])/s);x[0]=z[0]=0
    m=b[:,3]!=0; m[0]=False
    pair=sh(b[:,4]-b[:,5])/(16*s)
    grad=pc(pred)/s
    margin,_=confidence(b,pos,cost)
    confidenceZ=np.mean(margin)if len(pos)else 0
    basecode=risk(x,steps[0])
    for name,g in [('pair',pair),('mirror',pair[:,::-1]),('tangent',grad),('back',grad[:,::-1])]:
        if np.ptp(g)<1e-10:continue
        u=D(g);u[0]=0;en=u@u;u/=np.sqrt(en);a,d,c,sv=plane_part(x,z,u)
        thvar=np.log2(1+en/N)
        pwr=en/(N+en)
        e=x-z;norm2=z@z;score=z@u;zz=score**2/norm2 if norm2>1e-10 else 0.
        A=score*(u-(score/norm2)*z)if norm2>1e-10 else 0*u
        # One-way transfer from retained coefficients to coordinates with no AC pulses.
        B=((z*m)@u)*u*(~m)
        # Symmetric low-order frequency pairs. A priori, no label/target information.
        l=x.copy();sweep2=[]
        for yy in range(4):
            for xx in range(yy+1,4):
                f1=yy*w+xx;f2=xx*w+yy
                ex,ey=u[f1],u[f2]
                norm=math.hypot(ex,ey)
                if norm<1e-12:continue
                c1,s1=ex/norm,ey/norm
                l[f1],l[f2]=c1*x[f1]+s1*x[f2],c1*x[f2]-s1*x[f1]
        assert abs(l@l-x@x)<1e-6
        rows.append(dict(num=i,poc=q[0],kind=name,base=int(q[15]==0 and q[16]==0 and not q[11]),x=a,y=d,ax=c,ay=sv,
            n=N,sq=int(w==h),U=pwr,margin=confidenceZ,masked=int(q[18]==1 and np.ptp(pair)>1e-10),px=score,er=e@u,axp=zz,missing=1-u[m]@u[m],
            g=A@e,h=A@A,b=B@e,w=B@B,
            Bmax=((B@e)**2/(B@B) if B@B>1e-8 else 0),
            local=basecode-risk(l,steps[0]),rate=basecode))
 write(here/'capture'/k/'angle.csv',rows)
def report():
 out=[];co=[]
 for guide in ('pair','mirror','tangent','back'):
    sets=[]
    for k in long:
        d=dat(k,'angle')
        sets.append(d[d['kind']==guide])
    for k,train,val in [(long[0],sets[1],sets[0]),(long[1],sets[0],sets[1])]:
        def op(d):return d['U']>=.5
        scale=100/label(k)['bits']
        for pop in ('all','DCT2','onpair'):
            choose=lambda d: d if pop=='all'else d[d['base'if pop=='DCT2'else'masked']==1]
            p,t=map(choose,(train,val))
            for method in ['plane','plane-U','phase','phase-U','phase-US','missing','missing-U','missing-US','scale','scale-U','scale-US']:
                leg=method.split('-')[0];ex=method.split('-')[-1]
                if leg=='missing'and pop!='DCT2':continue
                def inputs(x):
                    if leg=='phase':g,h=x['g'],x['h']
                    elif leg=='missing':g,h=x['b'],x['w']
                    else:g,h=x['er']*x['px'],x['px']**2
                    return g,h
                def fit(data):
                    if leg=='plane':
                        a,b=data['x'],data['y'];u=np.arctan2(2*(a@b),a@a-b@b)/2
                        return (u+np.pi/4)%(np.pi/2)-np.pi/4
                    a,b=inputs(data)
                    return np.clip(a.sum()/max(1e-10,b.sum()),-1,1)
                def score(data,p):
                    if leg=='plane':
                        a,b=data['x'],data['y']
                        zz=risk(a,steps[0])+risk(b,steps[0])
                        c,s=np.cos(p),np.sin(p)
                        return zz-risk(c*a+s*b,steps[0])-risk(c*b-s*a,steps[0])
                    a,b=inputs(data)
                    return (2*p*a-p*p*b).sum()
                def flags(data):
                    if ex in ('U','US'):return (op(data)).astype(int)+2*((data['margin']<0).astype(int)if ex=='US'else 0)
                    return np.zeros(len(data))
                G=0;H=0
                for u in np.unique(flags(t)):
                    f=p[flags(p)==u];z=t[flags(t)==u];r=fit(f)
                    G+=score(z,r);H+=score(z,fit(z))
                    co.append(dict(**label(k),guide=guide,pop=pop,method=method,bucket=u,learn=r,ideal=fit(z),n=len(z),contribution=score(z,r)*scale))
                out.append(dict(**label(k),kind=guide,pop=pop,method=method,transfer=scale*G,in_sample=scale*H,n=len(t)))
            s=t[t['sq']==1]
            out.append(dict(**label(k),kind=guide,pop=pop,method='bands',transfer=scale*s['local'].sum(),in_sample=scale*np.maximum(0,s['local']).sum(),n=len(s)))
            if pop=='DCT2':out.append(dict(**label(k),kind=guide,pop=pop,method='missing-ceiling',transfer=scale*t['Bmax'].sum(),in_sample=0,n=len(t)))
 write('direction_cv.csv',out);write('fits.csv',co)
 for r in out:
    if r['kind'] in ('pair','tangent') and (r['pop']=='all'or r['method'].startswith('missing')):
        print(r['title'][:1],r['kind'][:2],r['method'],'%.5f %.5f'%(r['transfer'],r['in_sample']))
if __name__=='__main__':
 if 'build'in sys.argv:
    with cf.ProcessPoolExecutor(3)as p:list(p.map(make,keys))
 report()
