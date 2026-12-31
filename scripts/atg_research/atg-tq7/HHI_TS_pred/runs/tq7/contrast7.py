from lift7 import *
def fx(src):
 x,y,w=src;b,t=stage(y)
 v={}
 for code,m in [('z',x[:,:4]),('r',x[:,12:16]),('s',x[:,4:8]),('p',x[:,:4]-x[:,12:16]),('q',x[:,:12]),('o',x[:,12:24]),('g',x[:,8:12])]:
    k=m.shape[1];s=m.astype('f4');a=abs(s);T=t.astype('f4')[:,None]
    v[code]=s.sum(1)/(t*np.sqrt(k))
    v[code+'a']=a.mean(1)/t;v[code+'b']=a.max(1)/t
    if k==4:
        v[code+'d']=abs(s[:,0]-s[:,1])/t+abs(s[:,2]-s[:,3])/t
        v[code+'h']=abs(s[:,0]+s[:,1]-s[:,2]-s[:,3])/t
        v[code+'x']=s[:,0]+s[:,1];v[code+'y']=s[:,2]+s[:,3]
    for c in [1,3,6]:
        q=s.clip(-c*T,c*T)
        v[code+str(c)]=q.sum(1)/(t*np.sqrt(k))
    v[code+'w']=(np.sign(s)*(2*T-a).clip(0,T)*(a/T).clip(0,1)).sum(1)/(t*np.sqrt(k))
 v['y']=x[:,24]/t
 v['d']=np.sign(v['z'])*np.maximum(abs(v['z'])-2,0)
 v['e']=v['z']-.5*v['r']
 v['m']=v['z']-.25*v['s'];v['n']=v['r']-.25*v['y']
 v['a']=v['z']-.5*v['g'];v['b']=v['r']-.5*v['o']
 v['c']=v['z1']-.5*v['z3']
 return {a:b.astype('f4') for a,b in v.items()},y,w,t
def bin3(v,pat):
 a,b,c=pat
 def q(x,n=7):
    z=v[x]
    return (np.clip(np.floor(abs(z)*(2 if n==7 else 1)+.5),0,n)*np.sign(z)).astype('i4')
 z=q(a)*15+q(b)
 if c:
    level=(v[c]*2).clip(0,7).astype('i4')
    z=z*8+np.sign(z)*level
 return abs(z),np.sign(z)
def sets(p):
 vv,y,w,t=p;h=w/(.57*2**((y[:,2]+.25)/3))*100
 return vv,y,w,t,h
def screen(pat):
 tr,dev=pkgs;v,y,w,t,h=tr
 j,sg=bin3(v,pat);m=j.max()+1
 results=[];u,tv=bin3(dev[0],pat);m=max(m,u.max()+1)
 for key in ('I','ISG'):
    row=tags(y,key)*m+j;idx=tags(dev[1],key)*m+u
    H=1<<len(key);a=np.bincount(row,h*t*t,minlength=m*H)/len(learn)
    v0=np.bincount(row,h*t*y[:,0]*sg,minlength=m*H)/len(learn)
    v1=np.bincount(row,h*t*y[:,1]*sg,minlength=m*H)/len(learn)
    for b in [.0,.4]:
        v2=(v0*(1-b)+v1*b)/(a+.08)
        out=tv*v2[idx]*dev[3];s=np.round(out)
        cost=lambda x,i: (dev[4]*x*(2*dev[1][:,i]-x)).reshape(len(dev7),-1).sum(1)
        q=cost(s,0);r=cost(s,1)
        results.append(dict(method='+'.join(pat),group=key,beta=b,eq=q.mean(),post=r.mean(),pure=cost(out,0).mean(),**{k:f0 for k,f0 in zip(dev7,q)}))
 return results
if __name__=='__main__':
 rng=np.random.default_rng(527);ds=[]
 for k in dev7:
    x,y,r=read(k);ii=rng.integers(len(x),size=80000)
    ds.append((x[ii],y[ii],np.full(len(ii),len(x)/r/len(ii))))
 pkgs=[sets(fx(t))for t in [trainset(100000),[np.concatenate(x)for x in zip(*ds)]]]
 tasks=[(a,b,c)for a,b in [('z','r'),('z','y'),('r','y'),('z1','y'),('z3','y'),('z1','r'),('z3','r'),('z1','r1'),('z3','r3'),('z3','z1'),('q','o'),('z','p'),('q1','y'),('z','s'),('a','b'),('m','r'),('e','n'),('zw','y'),('c','y')]for c in ['','za','zb','zd','zh','pa','ra','qa']]
 with cf.ProcessPoolExecutor(5)as pool:res=sum(pool.map(screen,tasks),[])
 write('contrast.csv',res)
 for a in sorted(res,key=lambda r:-r['eq'])[:9]:print(a['method'],a['group'],a['beta'],*[round(v,4)for v in list(a.values())[3:]])
