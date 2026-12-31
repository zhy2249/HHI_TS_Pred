"""Finite offline selector design on archived price matrices (no native code)."""
from records import *
from functools import lru_cache
def transitions(k):
 p=Q/'control2'/k;src=Q/'materials'
 sig=js(p/'receipt.json')
 for fn,h in [('paths.csv','table'),('visits.csv','visits'),('twins.csv','twins')]:assert sig[h]==sha(p/fn)
 assert sha(p/'paths.csv')==sha(Q/'validation'/k/'paths.csv')
 dd='detail/'+k+'/'
 u=np.load(checked(src,dd+'pol.npz'),allow_pickle=False)['cols'].T
 rows=read(checked(src,dd+'pol.csv'));v=read(p/'visits.csv')
 # Attach each price row to its candidate's own post-scan labels.
 a=np.loadtxt(p/'paths.csv',skiprows=1,usecols=(0,1,2,3,15,16,23,24),delimiter=',',dtype='i8');a=a[a[:,2]<=3]
 e=np.loadtxt(p/'twins.csv',delimiter=',',dtype='i8')
 assert np.array_equal(a[:,0],e[:,0]);start=np.flatnonzero(a[:,2]==0)
 assert len(start)==len(v)
 a[start,3]=[int(w['originalEnd']) for w in v];end=np.r_[start[1:],len(a)]
 choose=[];j=0
 for t in rows:
    i=int(t['visit'])-1
    assert int(t['offset'])==j and int(t['id'])==int(v[i]['id'])and end[i]-start[i]==int(t['n'])
    choose.append(np.arange(start[i],end[i]));j+=int(t['n'])
 s=np.concatenate(choose);a=a[s];e=e[s]
 assert np.array_equal(u[:,1],a[:,7])and np.array_equal(u[:,2],a[:,6])and np.array_equal(u[:,3:],e[:,3:])and np.array_equal(u[:,0],(e[:,1]+e[:,2])>0)
 n=len(rows);start=np.array([int(t['offset']) for t in rows]);m=np.diff(np.r_[start,len(a)]);r=np.repeat(np.arange(n),m)
 wt=np.array([float(t['weight'])for t in rows]);lam=np.array([float(t['lam'])for t in rows])[r]
 assert np.allclose(np.bincount(a[start,1],wt),1.)
 cost=u[:,2:].astype(float)/lam[:,None]+u[:,1,None]/32768.
 b=mn(cost[:,0],start);gain=b[r,None]-cost
 mm=np.maximum.reduceat(gain,start,axis=0)
 stored=next(q for q in read(src/'results/polarity.csv')if q['case']==k)
 for val,name in [(mm[:,1],'plus'),(mm[:,2],'minus'),(mm[:,:3].max(1),'oracleAll')]:
    assert abs(100*(wt@val)/bits(k)-float(stored[name]))<1e-8
 h,l=e[:,1],e[:,2];K,L=a[:,5],a[:,4];t=a[:,3]
 assert t.min()==0 and t.max()==3
 features={'T':t,'KL':K%2+2*(L%2),'HL':h%2+2*(l%2),'H':h%2,'balance':(h>l).astype(int)+2*(l>h),'count':np.minimum(h+l,3),'TS':t+4*(h%2),'KSH':K%2+2*(L%2)+4*(h%2),'HLK':h%2+2*(l%2)+4*(K%2),'HLL':h%2+2*(l%2)+4*(L%2)}
 return gain[:,:3],r,wt,features,start
def old4(k):
 d=T/'study';t=np.load(checked(d,'certificate.npz'),allow_pickle=False)
 x=t[k+'_C'];x=x[np.argsort(x[:,0],kind='stable')];y=t[k+'_y'];a=x[::7];assert np.all(x[:,1].reshape(-1,7)==[0,8,10,11,12,13,14])
 assert all(np.all(x[:,j].reshape(-1,7)==a[:,j,None])for j in [0,2,3,5,6,7,8,9])
 r=iq(a[:,0])-1;ix=np.where(a[:,8]==-1)[0];assert np.array_equal(r[ix],np.arange(len(y)))
 g=x[:,10].reshape(-1,7);gain=g[:,[0,1,2,6]]-np.maximum.reduceat(g[:,0],ix)[r,None]
 assert np.allclose(gain[ix,0],-t[k+'_search'])
 K,L,S,V=[iq(a[:,j])for j in [3,2,6,7]]
 mode=iq(y[r,4]);a0=S*S>=4*V;a1=L+1>=8
 feat={'KL':K%2+2*(L%2),'SL':S%2+2*(L%2),'SK':S%2+2*(K%2),'energy':1*a0+2*a1,'shape':1*(mode>0)+2*(mode>3),'span':(L>=3)*1+(L>=7)*1+(L>=15)*1,'K':(K>=3)*1+(K>=6)*1+(K>=12)*1}
 assert np.allclose(t[k+'_H'][:,1],np.maximum.reduceat(gain[:,1],ix))
 return gain,r,np.ones(len(y)),feat,ix
def fold(data,t,key_n):
 g,r,w,feat,ix=data
 A=np.full((len(w),key_n,g.shape[1]),-1.e8)
 np.maximum.at(A,(r,feat[t]),g)
 assert np.allclose(A[:,:,0].max(1),0)
 return A
def rules(n,dim):
 return np.array(list(itertools.product(range(dim),repeat=n)),dtype='i4')
def exact(A,w,F):
 # Remove classes which cannot beat a row's unconditional guarantee.
 n=A.shape[1];L=A.min(2).max(1)
 live=(A.max(2)>L[:,None]+1e-12)
 u=live.sum(1);s=np.full(len(F),L@w)
 B=np.maximum(A-L[:,None,None],0)
 for h in range(n):
    idx=(u==1)&live[:,h];s+=(w[idx]@B[idx,h])[F[:,h]]
 ii=np.flatnonzero(u>1)
 if len(ii):
    for a in range(0,len(ii),100):
        ids=ii[a:a+100];res=np.zeros((len(ids),len(F)))
        for h in range(n):np.maximum(res,B[ids,h,:][:,F[:,h]],out=res)
        s+=w[ids]@res
 return s,u
def run(keys,name,fn):
 pools={k:fn(k) for k in keys};d0=pools[keys[0]];dim=d0[0].shape[1]
 tables=[];per=[];choice=[]
 for key in keys:
    G,idx,w,v,ix=pools[key]
    sg=lambda g:(w@g)*100/bits(key)
    r=first(-G[:,0],ix,idx);free=np.maximum.reduceat(G.max(1),ix);fixed=G[r].max(1)
    C=np.maximum.reduceat(G,ix,axis=0);q=w@C*100/bits(key)
    per.append(dict(case=key,arm=name,tu=round(w.sum()),price_entries=len(w),candidates=len(idx),free=sg(free),baseword=sg(fixed),value_reselect=sg(free-fixed),bestconstant=max(q),bestaction=int(np.argmax(q)),oracle_wins=w@(free>1.e-9),cheap_count=w@(free>.1),above1=w@(free>1),one_bit_upper=sg(np.maximum(free-1,0)),pos_avg=float(w@free/w.sum())))
 for t in d0[3]:
    n=max(int(x[3][t].max())for x in pools.values())+1;F=rules(n,dim);sc={};sig={}
    for k,x in pools.items():
        A=fold(x,t,n);s,u=exact(A,x[2],F)
        sc[k]=s*100/bits(k);sig[k]=(x[2]@(u>1))/x[2].sum()
        assert abs(s[0])<1e-6
        for j in [0,len(F)//2,len(F)-1,int(np.argmax(s))]:
            assert abs(s[j]-x[2]@A[:,np.arange(n),F[j]].max(1))<1.e-6
    for k in keys:
        tr=[p for p in keys if orig()[p]['title']!=orig()[k]['title']]
        score=np.mean([sc[p] for p in tr],0);j=int(np.argmax(score));hh=int(np.argmax(sc[k]))
        new=sc[k][j];fx='r'+''.join(map(str,F[j]))
        tables.append(dict(arm=name,case=k,view=t,keys=n,parameters=len(F),multi_fraction=sig[k],train='+'.join(tr),rule=fx,train_gain=score[j],test_gain=new,minus24=new-2400/bits(k),self=sc[k][hh],optimism=sc[k][hh]-new,self_rule='r'+''.join(map(str,F[hh]))))
    # Preserving every selected block: best fixed rule with no material negative per-block outcome.
    if n<=4:
        mins=np.full(len(F),np.inf);scores=np.zeros(len(F))
        for k,x in pools.items():
            AA=fold(x,t,n)
            for j,z in enumerate(F):
                mins[j]=min(mins[j],float(AA[:,np.arange(n),z].max(1).min()))
            scores+=sc[k]/len(keys)
        for h in [0,.01,.1,.5,1.,1e12]:
            ok=mins>=-h-1.e-8;j=np.argmax(np.where(ok,scores,-np.inf))
            choice.append(dict(arm=name,view=t,allowance=h,feasible=int(ok.sum()),rules=len(F),best=scores[j],worst=mins[j],rule='r'+''.join(map(str,F[j]))))
 write(name+'_rules',tables);write(name+'_ideal',per);write(name+'_safe',choice)
 for row in per:print(row['case'],name,*[round(row[n],5)for n in ['free','baseword','value_reselect','one_bit_upper']])
 for t in d0[3]:
    r=[p for p in tables if p['view']==t];print(name,t,np.round([np.mean([x['self']for x in r]),np.mean([x['test_gain']for x in r])]+[x['test_gain']for x in r],5),flush=True)
if __name__=='__main__':
 run(main()[-2:],'twin',transitions)
 run(main()[:4],'grid',old4)
