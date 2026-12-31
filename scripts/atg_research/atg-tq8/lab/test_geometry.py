from geometry import *
def audit():
 rng=np.random.default_rng(701)
 for n in range(1,10):
    for k in range(12):
        g,h=rng.normal(size=(2,n));c=rng.uniform(size=n);A,B=rng.random(2)+1.e-3
        a,b=optimum(g,h,c,A,B);s=np.array(list(itertools.product((-1,1),repeat=n)))
        assert abs(A*a*a+B*b*b-((s@(c*g))**2/A+(s@(c*h))**2/B).max())<1.e-7
 for i in range(20):
    v=tuple(rng.standard_normal((4,25)));l,h=inter(v,1)
    grid=np.stack([saved(v,t)for t in np.linspace(-1,1,1001)])
    assert np.allclose(grid.min(0),l,atol=.00101) and np.allclose(grid.max(0),h,atol=.00101)
 print('108 zonotope and 500 interval checks passed')
def go():
 audit()
 W=np.load(out/'fit.npz',allow_pickle=False);rows=[];all0=[]
 for k in main()+longlist('eval'):
    a=np.load(C/(k+'.npy'))
    for name in ['P','PCHI']:
        for arm in ['real','mix']:
            for sc in ['all','pulse','active']:
                rows.append(assess(k,a,W[name],name,arm,sc))
    for sc in ['all','pulse','active']:
        b=a if sc=='all'else a[a[:,6]==(0 if sc=='pulse'else 1)]
        m,d,v,e=vectors(b,0);c=b[:,10]*100/dem(k)
        D=dot(d,d);E=dot(v,v);g=dot(e,d);h=dot(e,v)
        ref=2*abs(g)-D
        r,s=optimum(g,h,c,c@D,c@E)
        all0.append(dict(k=k,scope=sc,events=len(b),single=((c@abs(g))/(c@D)-1)**2*(c@D),fit_same=r*r*(c@D)+s*s*(c@E)-c@ref,ideal_radial=c@(g*g/D-ref),ideal_plane=c@(g*g/D+h*h/E-ref),alpha=r,beta=s))
 write('geometry',rows);write('geometry_limit',all0)
 for ks in (main()[:4],main()[4:],longlist('eval')[:8],longlist('eval')[8:]):
    p=[x for x in rows if x['arm']=='mix'and x['tag']=='PCHI'and x['scope']=='all'and x['k'] in ks]
    q=[x for x in all0 if x['scope']=='all'and x['k']in ks]
    print(ks[0],np.round([np.mean([t[d]for t in p])for d in ['gain','late','fixed','past','lo1','hi1','aligned1','header']],5),np.round([np.mean([t[d]for t in q])for d in ['single','fit_same','ideal_radial','ideal_plane']],5))
if __name__=='__main__':go()
