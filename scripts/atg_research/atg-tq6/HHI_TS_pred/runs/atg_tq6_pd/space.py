from data import *
from statistics import mean
@lru_cache(None)
def cosine(n):
 c=np.cos(np.pi/n*np.arange(n)[:,None]*(np.arange(n)+.5))*np.sqrt(2/n)
 c[0]*=np.sqrt(.5)
 assert np.max(abs(c@c.T-np.eye(n)))<1e-12
 return c
def D(a):return (cosine(a.shape[0])@a@cosine(a.shape[1]).T).flatten()
def I(a,H,W):return cosine(H).T@a.reshape(H,W)@cosine(W)
def pc(p):
 v=np.pad(p,1,mode='edge')
 x=.5*(v[1:-1,2:]-v[1:-1,:-2]);y=.5*(v[2:,1:-1]-v[:-2,1:-1])
 x-=x.mean();y-=y.mean()
 a,b,c=(x*x).sum(),(x*y).sum(),(y*y).sum()
 theta=.5*math.atan2(2*b,a-c)
 return x*math.cos(theta)+y*math.sin(theta)
def risk(t,step):
 z=np.abs(t)
 n=np.floor(z/step).astype(int)
 r0=(z-n*step)**2+np.where(n>0,2+2*np.floor(np.log2(n.clip(min=1))),0)
 r1=(z-(n+1)*step)**2+2+2*np.floor(np.log2(n+1))
 return np.minimum(r0,r1).sum()
steps=(math.sqrt(6/math.log(2)),2.,4.)
def sweep(u):
 i=int(np.argmax(abs(u)));co=abs(u[i]);sgn=1. if u[i]>=0 else -1.
 t=u.copy();t[i]=0;si=np.linalg.norm(t)
 if si<=1e-10:return i,co,0.,t,sgn
 return i,co,si,t/si,sgn
def rotation(v,i,c,s,t,sgn):
 a=v[i]*sgn;b=v@t
 z=v+((c-1)*b-s*a)*t;z[i]=sgn*(a*c+b*s)
 return z
def orient(x,z,g,base):
 norm=np.linalg.norm(g);n=len(x)
 u=g/norm;i,c,s,t,sgn=sweep(u)
 y=rotation(x,i,c,s,t,sgn)
 assert abs(y[i]*sgn-x@u)<1e-7 and abs(y@y-x@x)<1e-6
 e=x-z
 a,b=x[i]*sgn,x@t
 h,j=z[i]*sgn,z@t
 A=a*h+b*j;B=b*h-a*j;Q=h*h+j*j
 r=(np.array(base)-np.array([risk(y,l)for l in steps])).tolist()
 cost=lambda x:np.minimum(x*x,3).sum()
 return dict(n=n,j=i,peak=c*c,omega=norm**2/n,X=x@x-x[0]**2,ERR=e@e-e[0]**2,
    proj=(x@u)**2,peakX=a*a,uni=(x@x-x[0]**2)/(n-1),uniE=(e@e-e[0]**2)/(n-1),
    E=(e@u)**2,peakE=e[i]**2,plane=(a-h)**2+(b-j)**2,
    ang=2*(math.hypot(A,B)-A),full=2*((c-1)*A+s*B),ca=A,cb=B,norm2=Q,
    weight=(z@u),res=e@u,ea=a-h,eb=b-j,za=h,zb=j,cos=c,sin=s,
    paid=r[0],fine=r[1],coarse=r[2],dead=cost(x)-cost(y),
    best=np.max(x[1:]**2),gain1=(y[i]**2>=3)-(int(x[i]**2>=3)))
def confidence(b,idx,k):
 q=b[idx,3];s=0
 for x in q:s=(s<<1)|int(x<0)
 if not len(idx):return [],s
 a=np.array([k[s^(1<<(len(idx)-1-i))]for i in range(len(idx))],float)
 return (a-k[s])/(a+k[s]+1),s
def keyrow(k):
 d=here/'capture'/k;meta=load(d/'record.json')
 return dict(clip=k,title=meta['title'],frames=meta['n'],qp=meta['qp'],bits=meta['bits'])
def extract(k):
 d=here/'capture'/k;meta=keyrow(k);cnt=collections.Counter();out=[];coef=[];cov=[];lms=[]
 mp=multipliers(k)if k not in long else {}
 for num,(q,b,pos,cost)in enumerate(blocks(k,True)):
    poc,xx,yy,w,h,qp,L,cqp,intra,ol,pl,sbt,ibc,mrg,aff,mts,nst,dr,ok,r0,r1,bcw,ciip,dmvr,geo,lic=q
    if ibc:cnt['ibc']+=1;continue
    l=lam0(q)
    if mp:
        lm=mp[poc,xx//128,yy//128]
        if not intra:lms.append(abs(lm/l-1))
        l=lm
    elif intra:
        l*=.5
    T=np.sqrt(l);N=w*h;pred=b[:,1].reshape(h,w).astype(float)
    src=(b[:,0]-b[:,1]).reshape(h,w)/T;rec=b[:,2].reshape(h,w)/T
    de=src-rec
    g=(b[:,4]-b[:,5]).reshape(h,w)/16./T
    g-=g.mean()
    active=not intra and ok==1 and np.ptp(g)>1e-9
    dct=int(mts==0 and nst==0 and not sbt)
    stats=dict(num=num,poc=poc,x0=xx,y0=yy,side='I'if intra else'P',cqp=cqp,nz=int((b[:,3]!=0).sum()),L=L,w=w,h=h,base=dct,diff=int(active),vis=int(ok==1),bi=int(dr==3),eqref=int(r0==r1),bcw=int(bcw!=2),ciip=ciip,dmvr=dmvr,aff=aff,lic=lic,sbt=sbt,sign=len(pos),map=ol,lambda_used=l)
    cov.append(dict(**stats,inter_energy=(src*src).sum(),err=(de*de).sum()))
    margin,pat=confidence(b,pos,cost)
    x=D(src);z=D(rec)
    if dct and len(pos):
        for j,ix in enumerate(pos):
            s=np.sign(b[ix,3]);m=abs(b[ix,3])
            p=pat^(1<<(len(pos)-j-1))
            flip=int(cost[p])-int(cost[pat])
            joint=0.
            for jj in range(len(pos)):
                if jj==j:continue
                k0=1<<(len(pos)-1-jj)
                joint+=(float(cost[p^k0])-cost[pat^k0]-flip)/(float(cost[p^k0])+cost[pat^k0]+cost[p]+cost[pat]+1)
            coef.append(dict(**stats,pos=ix,j=j,dc=int(ix==0),level=m,z=s*z[ix],error=s*(x[ix]-z[ix]),margin=margin[j],gap=flip,best=int(cost[pat]==min(cost)),joint=joint/max(len(pos)-1,1),unc=np.mean(g**2)))
    if intra:continue
    rootcost=[risk(x,t)for t in steps]
    dirs={}
    if active:
        dirs['pair']=g;dirs['mirror']=g[:,::-1]
    tangent=pc(pred)/T
    if np.ptp(tangent)>1e-8:
        dirs['tangent']=tangent;dirs['back']=tangent[:,::-1]
    for label,dd in dirs.items():
        g0=D(dd);g0[0]=0
        recst=orient(x,z,g0,rootcost)
        out.append(dict(**stats,kind=label,**recst,margin=float(np.mean(margin))if len(pos)else 0))
 for key,rows in [('dirs',out),('coef',coef),('cover',cov)]:write(d/f'{key}.csv',rows)
 assert not lms or max(lms)<1e-7
 print(k,len(cov),'directions',len(out),'signs',len(coef),'lambda',len(lms),max(lms)if lms else 'proxy',flush=True)
 return dict(**meta,ibc=cnt['ibc'],units=len(cov),checkedL=len(lms),relative_error=max(lms)if lms else'')
if __name__=='__main__':
 with cf.ProcessPoolExecutor(3)as pool:write('population.csv',list(pool.map(extract,keys)))
