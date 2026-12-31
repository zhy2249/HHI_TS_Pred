import checkra
from aggregate import *
from space import D,pc,steps,risk,sweep,rotation
checkra.arm()
ra=checkra.k
lb=[name for name in long if name.startswith("LB_")]
paths=lb+[ra];assert len(paths)==len(set(paths))==3
pi=math.pi
step=steps[0]
def penalty(m):
 return np.where(m==0,0.,2.+2.*np.floor(np.log2(np.maximum(1,m))))
def events(x,u,verify=False):
 # Gain over coding x, represented as constant + cosine + sine between thresholds.
 i,c,s,t,sg=sweep(u)
 a=x[i]*sg;b=x@t
 U=t*b;V=-t*a
 U[i]=sg*a;V[i]=sg*b
 C=x-U
 def code(v):
    m=np.floor(abs(v)/step)
    mask=(np.abs(v)-step*(m+.5))>(penalty(m+1)-penalty(m))/(2*step)
    return (m+mask)*np.sign(v)
 # At -pi use x-2U. Since ||x|| stays constant, all terms quadratic in cos and sin cancel.
 orig=code(x);start=code(x-2*U)
 fix=lambda n:np.sum(n*n*(step**2)+penalty(abs(n)))
 h0=np.array([fix(orig)-fix(start)+2*step*(start@C-orig@x),2*step*(start@U),2*step*(start@V)])
 radii=np.hypot(U,V)
 maximum=np.max(abs(C)+radii)
 m=np.arange(math.ceil(maximum/step)+1)
 e=(m+.5)*step+(penalty(m+1)-penalty(m))/(2*step)
 e=np.r_[e,-e]
 # Solve C+U*cos(theta)+V*sin(theta)=threshold and retain exact crossing direction.
 idx,j=np.nonzero(np.abs(e[:,None]-C[None,:])<radii[None,:])
 if len(j):
    z=e[idx]-C[j];phase=np.arctan2(V[j],U[j]);gamma=np.arccos(np.clip(z/radii[j],-1,1))
    ang=(np.r_[phase-gamma,phase+gamma]+pi)%(2*pi)-pi
    # increasing crossing changes signed index by +1
    a0=np.stack([-z,U[j],V[j]],axis=1)*(2*step)
    a0=np.vstack((a0,-a0))
    aa=np.column_stack((ang,a0))
 else:aa=np.empty((0,4))
 if verify:
    assert np.max(abs(aa[:,1:].sum(0)))<1e-7
    for theta in [-2.2,-1.,-.21,0,.9,math.acos(c),2.94]:
        z=rotation(x,i,math.cos(theta),math.sin(theta),t,sg)
        expected=risk(x,step)-risk(z,step)
        obs=point((h0,aa),theta)
        assert abs(obs-expected)<1e-6,(theta,obs,expected)
 return (h0,aa),math.acos(c)
def combine(records):
 if not records:return np.zeros(3),np.empty((0,4))
 return sum(r[0]for r in records),np.vstack([r[1]for r in records])
def point(rec,a):
 h,arr=rec;v=h+arr[arr[:,0]<a,1:].sum(0)
 return v[0]+v[1]*math.cos(a)+v[2]*math.sin(a)
def optimum(rec,low=-pi,high=pi):
 if high-low<1.e-10:return 0.,0.
 b,S=rec
 s=S[S[:,0].argsort()]
 v=np.vstack((b,b+s[:,1:].cumsum(0)))
 lo=np.maximum(low,np.r_[-pi,s[:,0]]);hi=np.minimum(high,np.r_[s[:,0],pi])
 valid=lo<=hi;lo=lo[valid];hi=hi[valid];P,Q,R=v[valid].T
 root=np.arctan2(R,Q)
 p=np.clip(root,lo,hi)
 def f(a):return P+Q*np.cos(a)+R*np.sin(a)
 best=np.maximum.reduce([f(lo),f(hi),f(p)])
 j=int(np.argmax(best))
 if best[j]<1e-8:return 0.,0.
 for a in (lo[j],hi[j],p[j]):
    if abs(P[j]+Q[j]*math.cos(a)+R[j]*math.sin(a)-best[j])<1e-8:return float(best[j]),float(a)
 raise AssertionError
def feature(k):
 dats=[];table=[]
 for n,(q,b,pos,cost)in enumerate(blocks(k)):
    if q[8] or q[12]:continue
    h,w=q[4],q[3];Q=math.sqrt(lam0(q));mat=lambda v:v.reshape(h,w).astype(float)
    p=mat(b[:,1]);x=D((mat(b[:,0])-p)/Q);x[0]=0
    d=mat(b[:,4]-b[:,5])/(16*Q)
    for kind,g in [('pair',d),('tangent',pc(p)/Q)]:
        if np.ptp(g)<1e-9:continue
        v=D(g);v[0]=0;en=v@v;u=v/np.sqrt(en)
        ev,phi=events(x,u,len(table)%41==0)
        full,a=optimum(ev);part,a1=optimum(ev,0,phi)
        direct=point(ev,phi)
        assert part+1e-6>=max(0,direct) and full+1e-6>=part
        if len(table)%41==0:
            i,c,s,t,sg=sweep(u)
            for A,Z in [(a,full),(a1,part)]:
                y=rotation(x,i,math.cos(A),math.sin(A),t,sg)
                assert abs(risk(x,step)-risk(y,step)-Z)<1e-6
        row=dict(num=n,kind=kind,base=int(q[15]==q[16]==0 and not q[11]),poc=q[0],high=int(en>=w*h),phi=phi,full=full,partial=part,direct=direct,angle=a,angle_part=a1)
        table.append(row);dats.append((row,ev))
 write(here/'capture'/k/'circle.csv',table)
 print(k,len(table),flush=True)
 return dats
def analyze():
 results=[];per=[];fitted=[]
 with cf.ProcessPoolExecutor(3)as p:r=dict(zip(paths,p.map(feature,paths)))
 for k in paths:
    other=[w for w in lb if w!=k];assert k not in other and ra not in other
    s=100/label(k)['bits']
    for kind in ['pair','tangent']:
        for policy in ['all','DCT2']:
            choose=lambda n:[v for v in r[n]if v[0]['kind']==kind and (policy=='all'or v[0]['base'])]
            train=[v for w in other for v in choose(w)];test=choose(k)
            raw=[t[0] for t in test]
            combo=combine([a[1]for a in test])
            best,angle=optimum(combo,-pi/2,pi/2)
            _,a=optimum(combine([v[1]for v in train]),-pi/2,pi/2)
            b=[optimum(combine([v[1]for v in train if v[0]['high']==j]),-pi/2,pi/2)[1]for j in [0,1]]
            result=dict(**label(k),guide=kind,pop=policy,n=len(test),circle_eq=s*sum(v['full']for v in raw),partial_eq=s*sum(v['partial']for v in raw),all_eq=s*sum(v['direct']for v in raw),either_eq=s*sum(max(v['direct'],0.)for v in raw),same_opt=s*best,fit_deg=math.degrees(angle),test_deg=math.degrees(a),test_lo=math.degrees(b[0]),test_hi=math.degrees(b[1]),cross=s*point(combo,a),conditional=s*sum(point(ev,b[v['high']])for v,ev in test),full_per=sum(v['full']for v in raw)/len(test),partial_per=sum(v['partial']for v in raw)/len(test))
            results.append(result)
            for j in [0,1]:
                z=[ev for v,ev in test if v['high']==j]
                fitted.append(dict(**label(k),guide=kind,pop=policy,high=j,n=len(z),deg=math.degrees(b[j]),eq=s*point(combine(z),b[j])))
            for poc in sorted({v['poc']for v in raw}):
                sub=[(v,ev)for v,ev in test if v['poc']==poc]
                per.append(dict(**label(k),guide=kind,pop=policy,poc=poc,n=len(sub),free=sum(v['full']for v,e in sub)*s,partial=sum(v['partial']for v,e in sub)*s,alignment=sum(v['direct']for v,e in sub)*s,cross=sum(point(e,a)for v,e in sub)*s,conditional=sum(point(e,b[v['high']])for v,e in sub)*s))
            print(k,kind,policy,' '.join('%.5f'%result[x]for x in ('circle_eq','partial_eq','all_eq','same_opt','cross','conditional')),flush=True)
 write('circle.csv',results);write('circle_frame.csv',per);write('circle_fit.csv',fitted)
if __name__=='__main__':analyze()
