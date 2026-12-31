from circle import *
def bestpath(g,r):
 # transitive max over earlier nonzero symbols with exact Rice gap quotient
 N=len(g);m=1<<r
 # floor((i-1-j)/m) = floor((i-1)/m) - floor(j/m) - [j%m > (i-1)%m]
 best=np.full(m,-1e100);best[0]=0.
 who=np.zeros(m,int);prev=np.zeros(N+1,int);D=np.zeros(N+1)
 for i,x in enumerate(g,1):
    L=i-1;d=L%m
    j=int(best[:d+1].argmax());v=best[j]
    if d+1<m:
        t=d+1+int(best[d+1:].argmax())
        if best[t]+1>v:j=t;v=best[t]+1
    D[i]=x+v-(L>>r)-(5+r)
    prev[i]=who[j]
    if D[i]+(i>>r)>best[i%m]:
        who[i%m]=i;best[i%m]=D[i]+(i>>r)
 i=int(np.argmax(D));ix=[];val=D[i]
 while i:ix.append(i-1);i=prev[i]
 ix=ix[::-1];gap=np.diff([-1]+ix)-1
 bits=int(len(ix)*(5+r)+sum(gap>>r));assert abs(sum(g[ix])-bits-val)<1e-6
 return val,ix,bits
def charge(G):
 code=G.argmax(axis=1)+1;g=G.max(axis=1)
 gain,idx,bits,r=max([(*bestpath(g,r),r)for r in range(8)],key=lambda x:x[0])
 if gain<=4:return [],0,1,0,code
 return idx,float(g[idx].sum()),bits+5,r,code
def raw_bits(ix,r,code):
 a='0'if not ix else '1'+format(r,'03b');last=-1
 for i in ix:
    d=i-last-1
    rem=format(d%(1<<r),'0%db'%r)if r else ''
    a+='1'+'0'*(d>>r)+'1'+rem+format(code[i],'03b');last=i
 return a+('0'if ix else '')
def parse(s):
 it=iter(s);out=[]
 if next(it)=='1':
    v=lambda w:int(''.join(next(it)for _ in range(w)),2)if w else 0
    r=v(3);i=-1
    while next(it)=='1':
        n=0
        while next(it)=='0':n+=1
        i+=1+(n<<r)+v(r)
        out.append((i,v(3)))
 assert not list(it)
 return out
def unit():
 import itertools
 rng=np.random.default_rng(7107)
 for n in (1,4,8,10):
    for m in range(8):
        a=rng.uniform(-2,17,(n,7));v=a.max(1)
        x,ix,b=bestpath(v,m)
        assert abs(x-max(sum(v[list(j)])-(m+5)*len(j)-sum((np.diff([-1]+list(j))-1)>>m) for q in range(n+1)for j in itertools.combinations(range(n),q)))<1e-6
        ii,net,cst,r,code=charge(a)
        packet=raw_bits(ii,r,code)
        assert len(packet)==cst and parse(packet)==[(i,code[i])for i in ii]
def evaluate(k):
 rows=[];sol=[];samples=[]
 v=label(k);scale=100/v['bits'];raw=collections.defaultdict(list)
 alphas=np.arange(1,8)[:,None]*pi/4;C=np.cos(alphas);S=np.sin(alphas)
 for n,(q,b,pos,cost)in enumerate(blocks(k)):
    if q[8]or q[12]:continue
    w,h=q[3:5];N=w*h;W=math.sqrt(lam0(q));mat=lambda v:v.reshape(h,w).astype(float)
    p=mat(b[:,1]);x=D((mat(b[:,0])-p)/W);x[0]=0
    d=mat(b[:,4]-b[:,5])/(16*W)
    step2=np.array(steps)[:,None,None]
    def risk0(z):
        m=np.floor(abs(z)/step2)
        err=lambda t:(abs(z)-t*step2)**2+penalty(t)
        return np.minimum(err(m),err(m+1)).sum(axis=2)
    p0=risk0(x[None,:])
    for kind,g in [('pair',d),('gradient',pc(p)/W)]:
        if np.ptp(g)<1e-9:continue
        ops=[]
        for mode in ['true','mirror','fixed']:
            if mode=='fixed':
                i=1;sg=1;t=np.zeros_like(x);t[w]=1.
            else:
                u=D(g if mode=='true'else g[:,::-1]);u[0]=0;u/=np.linalg.norm(u)
                i,co,si,t,sg=sweep(u)
                if si<=1e-10:t=np.zeros_like(x);t[1 if i!=1 else w]=1
            a=x[i]*sg;r=x@t
            z=x[None,:]+((C-1)*r-S*a)*t
            z[:,i]=(sg*(a*C+r*S)).ravel()
            assert np.max(abs((z*z).sum(1)-x@x))<1e-6
            px=p0-risk0(z)
            raw[kind,mode].append((n,q[0],int(q[15]==0 and q[16]==0 and not q[11]),px))
 for (kind,mode),lst in raw.items():
    for cat in ['all','DCT2']:
        a=[z for z in lst if cat=='all'or z[2]]
        mat=np.array([z[3]for z in a])
        for j,z in enumerate(steps):
            H=mat[:,j,:];g=np.maximum(H.max(1),0)
            ix,tot,bits,r,code=charge(H)
            packet=raw_bits(ix,r,code);assert len(packet)==bits and parse(packet)==[(i,code[i])for i in ix]
            row=dict(**v,guide=kind,direction=mode,pop=cat,step=z,n=len(g),free=g.sum()*scale,flat=(g.sum()-3*len(g))*scale,exception=len(ix),gross=tot,paid_bits=bits,net=scale*(tot-bits),exponent=r)
            rows.append(row)
            if not j:
                for i in ix:sol.append(dict(**v,guide=kind,direction=mode,pop=cat,number=a[i][0],poc=a[i][1],j=i,angle=int(code[i]),profit=g[i]))
                if cat=='all':
                    for i in range(len(g)):samples.append(dict(title=v['title'],frames=v['frames'],guide=kind,orientation=mode,order=i,poc=a[i][1],benefit=float(H[i].max()),angle=int(code[i])))
 return rows,sol,samples
if __name__=='__main__':
 unit()
 with cf.ProcessPoolExecutor(3)as p:result=list(p.map(evaluate,paths))
 for i,f in enumerate(('packet','exceptions','margins')):
    write(f+'.csv',[v for acts in result for v in acts[i]])
 for r in csvread('packet.csv'):
    if float(r['step'])==step and r['pop']=='all':
        print(r['title'][:3],r['frames'],r['guide'][:2],r['direction'],r['exception'],r['paid_bits'],*(round(float(r[q]),5) for q in ['free','flat','net']))
