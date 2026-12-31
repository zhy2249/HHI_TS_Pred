from early import matrix
from flexibility import *
tasks=['bi','N','other','larger','energy']
def columns(k):
 a=csvread(k+'-early.csv')
 return [{g:float(v) for g,v in row.items()}for row in a]
def rawtag(a):
 return np.array([2*(int(t['nprev']>0)+int(t['ac'])+int(t['hot']))+int(t['small'])for t in a],int)
def groups(x,K):
 # Enumerate partitions using the smallest remaining index as the pivot.
 @lru_cache(None)
 def solve(sel,n):
    if n==1:return x[sel],[sel]
    bit=sel&-sel;s=sel^bit;v=-1.e100;who=None
    while s:
        if s.bit_count()>=n-1:
            a,b=solve(s,n-1);c=a+x[sel^s]
            if c>v:v=c;who=[sel^s]+b
        s=(s-1)&(sel^bit)
    return v,who
 cost,win=solve(255,K);mapping=np.array([next(j for j,r in enumerate(win)if r>>i&1)for i in range(8)])
 assert len(set(mapping))==K
 return cost,win,mapping
def learn(a,b,degree=12.):
 A=matrix(a)['base'];B=matrix(b)['base'];ha=rawtag(a);hb=rawtag(b)
 mask=(np.arange(256)[:,None]>>np.arange(8))&1
 res=[];values=[]
 for t in tasks:
    target=lambda u:np.array([int(r[t]>0)for r in u])
    observe=lambda u:np.array([t in ('bi','N')or r['N']>0 for r in u])
    u,v=observe(a),observe(b)
    y,z=target(a)[u],target(b)[v];x0,X=A[u],B[v];lab,idx=ha[u],hb[v]
    w=lr(x0,y,tau=4.);base=x0@w;test=X@w
    # Penalized exact logistic offsets. Group identical logits once for speed.
    x,ids=np.unique(base,return_inverse=True);counts=np.zeros((8,len(x)))
    np.add.at(counts,(lab,ids),1)
    ct=mask@counts;cty=mask@np.bincount(lab,y,minlength=8);nsel=ct.sum(1)
    b0=mask@np.bincount(lab,code(y,base),minlength=8)
    theta=np.zeros(len(mask))
    for _ in range(15):
        p=prob(x[None,:]+theta[:,None]);grad=cty-(p*ct).sum(1)-degree*theta
        theta+=grad/(degree+(p*(1-p)*ct).sum(1))
    d=theta[:,None];px=np.logaddexp(0,x[None,:]+d)-np.logaddexp(0,x[None,:])
    score=(cty*theta-(px*ct).sum(1)-.5*degree*theta**2)/(np.log(2)*len(y))
    assert score.min()>=-1.e-8
    values.append(score);res.append((theta,z,test,idx,len(y)))
 G=np.array(values);out=[];paths0=[]
 for n in [1,2,4,8]:
    optimal,classes,mapping=groups(G.mean(0),n)
    paths0.append(mapping)
    for i,t in enumerate(tasks):
        th,z,test,idx,count=res[i];old=code(z,test)
        lcs,bc,bi=groups(G[i],n)
        def report(c,p):
            off=th[np.array(c)[p[idx]]];s=code(z,test+off)
            return float(np.mean(old-s))
        combo=report(classes,mapping);solo=report(bc,bi)
        out.append(dict(target=t,classes=n,ntrain=count,ntest=len(z),tag='s'+''.join(map(str,mapping)),ind='s'+''.join(map(str,bi)),
            base=old.mean(),common=combo,separate=solo,train_common=sum(G[i,z]for z in classes),train_single=lcs))
 return out,paths0
def generate():
 a={k:columns(k)for k in paths}
 r=[];hist=[];maps={}
 for k in paths:
    for phase in ['chronology','opposite']+(['noParty']if k==ra else []):
        if phase=='chronology':
            i=[x for x in a[k]if x['order']<16];v=[x for x in a[k]if x['order']>=16]
        else:
            i=[x for kw in lb if kw!=k and (phase!='noParty'or kw==lb[0])for x in a[kw]];v=a[k]
        rows,H=learn(i,v);maps[k,phase]=H
        for x in rows:r.append(dict(**lbl(k),fold=phase,**x))
        if phase=='opposite':
            for n in (1,2,4,8):
                m=[q for q in rows if q['classes']==n]
                print(k[:9],n,m[0]['tag'],' '.join('%.5f'%w['common']for w in m),'mean %.5f sep %.5f'%(np.mean([x['common']for x in m]),np.mean([x['separate']for x in m])),flush=True)
    h=rawtag(a[k])
    for addr in range(8):
        chosen=[v for t,v in zip(h,a[k])if t==addr]
        hist.append(dict(**lbl(k),addr=addr,n=len(chosen),**{z:sum(v[z]>0 for v in chosen)for z in tasks}))
 write('partitions.csv',r);write('early_hist.csv',hist)
 return maps
def match(k):
 a=columns(k);m={}
 for row,h in zip(a,rawtag(a)):
    p,x,y,w,l=[int(row[f]) for f in ['poc','x','y','w','h']]
    for t in range(x,x+w,4):
        for u in range(y,y+l,4):
            assert (p,t,u)not in m
            m[p,t,u]=h
 b=subset(k);r=np.array([m.get((v['poc'],v['x'],v['y']),-1)for v in b])
 return r
def combine(k,training,fold,v):
 a=np.concatenate([subset(q)for q in training]);b=subset(k)
 ta=np.concatenate([match(q)for q in training]);tb=match(k)
 ka=np.where(ta<0,4,v[ta]);kb=np.where(tb<0,4,v[tb])
 Z0,T0=get(a,b)
 C=prepare_cost2(b);R0=rates2(T0);t0=price2(b,C,R0);default=labelprice2(b,R0)
 base=alternate(a);target=alternate(b)
 out=[]
 for src,zkey in [('front',''),('raw',''),('mass','mass'),('wire','wire'),('front+mass','mass'),('front+wire','wire'),('cross','wire')]:
    A,U=Z0,T0
    if src.startswith('front'):A,U=more(a,b,A,U,ka,kb)
    if src=='raw':A,U=more(a,b,A,U,ta+1,tb+1)
    if src=='cross':A,U=more(a,b,A,U,7*ka+base['wire'],7*kb+target['wire'])
    elif zkey:A,U=more(a,b,A,U,base[zkey],target[zkey])
    R=rates2(U);u=price2(b,C,R)
    scale=100./lbl(k)['bits']
    for tariff in [0,4]:
        acts=np.flatnonzero(ACTIONS[:,2]==0);flags=tariff*(acts!=0)
        J=np.arange(len(b));opt0=(t0[:,acts]+flags).argmin(1);opt1=(u[:,acts]+flags).argmin(1)
        best0=(t0[:,acts]+flags)[J,opt0];best1=(u[:,acts]+flags)[J,opt1]
        _,z=best_path(b,C,R0,acts[opt0]);frozen=best0+codes(z,R)-codes(z,R0)
        qpath=(u[:,acts]+flags)[J,opt0]
        assert np.all(frozen>=best1-1e-7)
        out.append(dict(**lbl(k),fold=fold,label=src,tariff=tariff,n=len(b),hidden=sum(tb<0),observed=scale*sum(default-labelprice2(b,R)),reprice=scale*sum(best0-frozen),search=scale*sum(frozen-best1),Q=scale*sum(frozen-qpath),PT=scale*sum(qpath-best1),joint=scale*sum(best0-best1)))
 return out
if __name__=='__main__':
 maps=generate()
 rs=[v for k,tr,t in jobs for v in combine(k,tr,t,maps[k,'noParty'if t=='noParty'else'opposite'][2])]
 write('cascades.csv',rs)
 for z in rs:
    if z['tariff']==0:print(z['title'][:3],z['fold'],z['label'],'%+.5f %.5f %.5f'%(z['observed'],z['search'],z['joint']))
