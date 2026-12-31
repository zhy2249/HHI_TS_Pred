from prepare import *
def logit(p):return np.log(p)-np.log1p(-p)
def prob(x):return 1/(1+np.exp(-np.clip(x,-25,25)))
def code(y,t):return np.logaddexp(0,(1-2*y)*t)/np.log(2)
def lr(X,y,off=None,tau=16.0):
 if off is None:off=0.
 w=np.zeros(X.shape[1])
 for _ in range(16):
    p=prob(off+X@w);A=X.T@(X*(p*(1-p))[:,None])
    A.flat[::A.shape[0]+1]+=tau
    step=np.linalg.solve(A,X.T@(y-p)-tau*w)
    w+=step
    if np.linalg.norm(step)<1e-9:break
 return w
def split(k,which='core'):
 return np.genfromtxt(F8/(k+'-'+which+'.csv'),delimiter=',',names=True,dtype='f8')
def level(t):
 a=t['mi'];b=t['mj'];c=t['mc']
 m=a+b+c;o=t['oi']+t['oj']+t['oc'];d=np.sign(a-b)
 wire=np.where(m==0,0,2+d+3*(m>=3))
 return m,o,d,wire.astype(int)
def names(t):
 m,o,d,wire=level(t);L=t['L'];ni=t['left'];nj=t['up']
 # Grouping decisions depend only on signals available by the low spectral triplet.
 n1=t['Lx']*t['h']-t['Ly']*t['w']
 base=((L>=3)*3+np.minimum(L,2)*(L<3)).astype(int)
 tile=(ni>0)*1+(nj>0)*2
 active=np.where(ni+nj==0,0,np.minimum(2,(ni+nj)//3)+1)
 approach=np.where(L==0,0,2+np.sign(n1)+3*(L>=16))
 return {n:v.astype(int) for n,v in dict(none=wire*0,prior=active,axis=1+d,mass=np.minimum(3,m),count=np.minimum(3,o),total=np.minimum(6,m),
  shape=2+np.sign(t['w']-t['h'])+3*(t['w']*t['h']>=128),previous=np.sign(ni-nj)+1+3*(ni+nj>=3),Lstage=base,Ldir=approach,extent=np.minimum(6,np.floor(np.log2(1+L))),
  density=np.minimum(6,t['preK']),dq=t['st'],wire=wire,excess=np.minimum(3,m-o),CS=np.minimum(6,wire*0+t['mc']),
  coding=t['merge']+2*t['sbt'],coarse=np.minimum(6,2*np.minimum(3,o)+(m>o))).items()}
def reg_matrix(k):
 a=split(k,'all');e=split(k,'regular')
 d=np.searchsorted(a['num'],e['num']);y=a[d]
 assert (y['num']==e['num']).all()
 T=(y['L']==e['j']);A=np.log2(y['w']*y['h']);q=y['Qcu']
 loc=e['l'];gt=e['gt'];cells=np.stack([(loc==i)*1. for i in range(3)],1)
 features=np.column_stack([cells,T,(A-6)/2,(q-34)/6,y['I'],y['merge'],y['sbt'],e['g']==0,np.minimum(5,np.log2(1+y['L']-e['j']))/3,
    e['state']==1,e['state']==2,e['state']==3])
 m,o,d,w=level(e);v=np.sign(y['Lx']*y['h']-y['Ly']*y['w'])
 C=np.log2(1+e['mc']);K=np.log2(1+e['oc']);loc2=(loc==2)*1.-(loc==1)
 own=np.log2(1+e['m']);owno=np.log2(1+e['o'])
 theta=names(y)
 # The group descriptors in e do not use any label of the last triplet.
 feats={'base':features}
 def add(name,cols):feats[name]=np.column_stack([features,*cols])
 add('space',[(y['left']>0),(y['up']>0),y['left']/3,y['up']/3])
 add('last',[np.log2(1+y['L'])/3,v,v*loc2,(y['L']>=16)])
 add('rawCount',[own/2,owno,e['m']>e['o'],(own-owno)/2])
 add('orient',[d,d*loc2,(d==0)*1.,np.log2(1+abs(e['mi']-e['mj']))/2])
 add('mass',[(m==v)*1. for v in range(1,6)]+[m>=6])
 add('wire',[(w==v)*1. for v in range(1,7)])
 add('shared',[np.log2(1+m)/2,np.log2(1+o)/2,C,K,d*loc2,(m>o)*1.])
 add('joint',[np.log2(1+m)/2,np.log2(1+o)/2,C,K,d*loc2,(m>o)*1.,v*loc2,np.log2(1+y['L'])/3,y['up']/3,y['left']/3])
 add('dummy',[(np.roll(w,1)==v)*1. for v in range(1,7)])
 return e,feats,y
def analyze():
 facts={k:reg_matrix(k)for k in dev+test};out=[]
 for tar in test+dev:
    train=dev if tar in test else [k for k in dev if lbl(k)['title']!=lbl(tar)['title']]
    for flag in [0,1]:
        def one(k):
            t,features,y=facts[k];mask=t['gt']==flag
            return t[mask],{a:b[mask]for a,b in features.items()},y[mask]
        tt,x,zz=one(tar);z=[one(k)for k in train];target=tt['truth']
        for mode in ('raw','w1','p3'):
            p0=logit((tt[mode]+.5)/512)
            off=logit((np.concatenate([d[0][mode]for d in z])+.5)/512)
            truth=np.concatenate([d[0]['truth']for d in z])
            costs={'asLogged':code(target,p0)}
            for name,xt in x.items():
                X=np.vstack([v[1][name]for v in z])
                # One fit per bin family, logits calibrated with equal shrinkage.
                p=p0+xt@lr(X,truth,off)
                costs[name]=code(target,p)
            for pop,sel in [('all',tt['l']>=0),('first',tt['g']==0),('inter0',(tt['g']==0)&(zz['I']==0)),('intra0',(tt['g']==0)&(zz['I']==1))]:
                base=costs['base'][sel].sum();raw=costs['asLogged'][sel].sum()
                for a,v in costs.items():
                    n=v[sel].sum();out.append(dict(**lbl(tar),fold='transfer'if tar in test else'cross',reg=['sig','gt'][flag],startmodel=mode,scope=pop,label=a,n=int(sum(sel)),raw=raw,context=base,cost=n,change=100*(base-n)/lbl(tar)['bits'],vs_logged=100*(raw-n)/lbl(tar)['bits']))
 write('bin_cost.csv',out)
 total=[]
 for tar in test+dev:
    for mode,pop,name in itertools.product(['raw','w1','p3'],['all','first','inter0','intra0'],facts[tar][1]):
        sub=[r for r in out if r['title']==lbl(tar)['title']and r['qp']==lbl(tar)['qp']and r['scope']==pop and r['label']==name and r['startmodel']==mode]
        assert len(sub)==2
        total.append(dict(**lbl(tar),fold=sub[0]['fold'],startmodel=mode,scope=pop,label=name,**{v:sum(r[v] for r in sub)for v in ['n','raw','context','cost','change','vs_logged']}))
 write('bin_sum.csv',total)
 for r in total:
    if r['scope']=='all'and r['fold']=='transfer'and (r['startmodel']=='raw'or r['label']in ['wire','shared','last']):
        print(r['title'],r['startmodel'],r['label'],round(r['change'],5),round(r['vs_logged'],5))
if __name__=='__main__':analyze()
