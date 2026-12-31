from price import *
def water(v):
 # Any deterministic assignment pays at least H(A) under a single memoryless prior,
 # maximize concave log-mixture to bound its profit. Include a rigorous FW gap.
 M=np.exp2(v-np.max(v,axis=1)[:,None]);n,m=v.shape
 p=np.full(m,1/m)
 for it in range(2500):
    z=M@p
    gr=M.T@(1./z)/n
    if gr.max()-1<1e-8:break
    p*=gr;p=np.maximum(1e-70,p);p/=sum(p)
 z=M@p
 upper=np.sum(np.log2(z)+v.max(1))+(np.max(M.T@(1/z))-n)/np.log(2)
 gap=(np.max(M.T@(1/z))-n)/np.log(2)
 return upper,gap
def lower(v,p=None):
 n,m=v.shape
 if p is None:p=np.full(m,1/m)
 for j in range(60):
    c=v+np.log2(p+1.e-200);t=np.argmax(c,axis=1);q=np.bincount(t,minlength=m)/n
    if np.array_equal(q,p):break
    p=q
 return np.max(v+np.log2(p+1e-200),1).sum(),p
def study(k):
 v=label(k);s=100/v['bits']
 data=dat(k,'dirs');out=[];actions=[]
 for guide in ('pair','gradient'):
    table=[];frozen=[];U=[];class2=[];gord=[]
    for num,(q,b,pos,cost)in enumerate(blocks(k)):
        if q[8]or q[12]:continue
        w,h=q[3:5];W=math.sqrt(lam0(q))
        pred=b[:,1].reshape(h,w).astype(float)
        g=(b[:,4]-b[:,5]).reshape(h,w)/(16*W)if guide=='pair' else pc(pred)/W
        if np.ptp(g)<=1e-9:continue
        u=D(g);u[0]=0;energy=u@u;u/=math.sqrt(energy)
        x=D((b[:,0].reshape(h,w)-pred)/W);x[0]=0
        ord2=q[15]==0 and q[16]==0 and not q[11]
        i,co,si,t,sg=sweep(u)
        if si<=1e-10:t=np.zeros_like(x);t[1 if i!=1 else w]=1
        a=sg*x[i];r=x@t
        T=np.arange(0,8)[:,None]*pi/4;C=np.cos(T);S=np.sin(T)
        z=x[None,:]+((C-1)*r-S*a)*t
        z[:,i]=(sg*(a*C+r*S)).ravel()
        m=np.floor(abs(z)/step)
        err=lambda n:(abs(z)-step*n)**2+penalty(n)
        val=np.minimum(err(m),err(m+1)).sum(axis=1)
        table.append(val[0]-val)
        U.append(energy>=w*h);class2.append(ord2)
        y=D(b[:,2].reshape(h,w).astype(float)/W);y[0]=0
        A=a*sg*y[i]+r*(y@t);B=r*sg*y[i]-a*(y@t)
        frozen.append((2*((C-1)*A+S*B)).flatten())
        gord.append(num)
    for label0,ar in [('requant',table),('fixed',frozen)]:
        G=np.array(ar)
        for pop in ('all','DCT2'):
            sel=np.ones(len(ar),bool)if pop=='all'else np.array(class2);M=G[sel]
            ix,tot,bits,r,code=charge(M[:,1:])
            free=M.max(1).sum();flat=free-3*len(M)
            if label0=='requant':
                baseline=next(u for u in csvread('packet.csv')if u['title']==v['title'] and int(u['frames'])==v['frames'] and u['guide']==guide and u['direction']=='true'and u['pop']==pop and float(u['step'])==step)
                assert abs(free*s-float(baseline['free']))<1e-7
                assert abs((tot-bits)*s-float(baseline['net']))<1e-7
            else:
                dt=data[data['kind']==('pair'if guide=='pair'else'tangent')]
                if pop!='all':dt=dt[dt['base']==1]
                assert np.max(abs(M[:,2]-2*(dt['cb']-dt['ca'])))<1.e-6
            for cond in ('one','energy'):
                groups=np.zeros(len(M),int)if cond=='one'else np.array(U)[sel].astype(int)
                top=relax=gap=lo=0.
                for j in np.unique(groups):
                    X=M[groups==j]
                    val,g=water(X);relax+=val;gap+=g
                    lo+=max(0.,lower(X)[0]);top+=max(X.sum(0))
                assert free+1.e-5>=lo and relax+1.e-5>=lo and relax+1e-5>=top
                out.append(dict(**v,guide=guide,pop=pop,objective=label0,prior=cond,n=len(M),free=free*s,three=flat*s,sparse=(tot-bits)*s,gross=tot,sidebits=bits,exceptions=len(ix),one_angle=top*s,entropy_lower=lo*s,entropy_upper=min(relax,free)*s,tangent_gap=gap*s))
        for i,a0 in enumerate(G):
            actions.append(dict(key=k,guide=guide,mode=label0,num=gord[i],dct=int(class2[i]),high=int(U[i]),**{'d%d'%j:x for j,x in enumerate(a0[1:],1)}))
 write(here/'capture'/k/'actions.csv',actions)
 return out
if __name__=='__main__':
 with cf.ProcessPoolExecutor(3)as p:a=[v for trial in p.map(study,paths)for v in trial]
 write('bounds.csv',a)
 for v in a:
    if v['pop']=='all'and v['prior']=='energy':print(v['title'][:3],v['frames'],v['guide'][:2],v['objective'][:2],*(round(v[f],6)for f in ['free','sparse','one_angle','entropy_lower','entropy_upper','tangent_gap']))
