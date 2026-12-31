"""Small finite cell immediately before DC. No signs, aggregate diagnostics only."""
from collections import defaultdict
from itertools import product
import numpy as np
def key(x):
    return sum(x),sum(t!=0 for t in x),(x[1]+x[3])&1
def idx(st,x):
    out=[]
    for a in x:
        out.append((2*a-(st&1)) if a else 0)
        st=((st&1)<<1)^((st>>1)^(a&1))
    return out,st
def profile():
    g=defaultdict(list)
    for x in product(range(8),repeat=5):
        g[key(x)].append(x)
    return g
FULL=profile()
summary=defaultdict(lambda:[0,0,0,0,0])
cache={}
def score(st,x):
    if (st,x) in cache:return cache[st,x]
    w=np.array(FULL[key(x)],dtype='i4')
    a=np.full(len(w),st);norm=np.zeros(len(w),int)
    q0,end=idx(st,x)
    for i,v in enumerate(w.T):
        q=np.where(v,2*v-(a&1),0)
        norm+=(q-q0[i])**2
        a=((a&1)<<1)^((a>>1)^(v&1))
    assert np.all(a==end)
    same=(w!=0)==(np.array(x)!=0)
    d=norm[norm!=0]
    cache[st,x]=(len(w),int(same.all(axis=1).sum()),int(min(d,default=-1)),int((d<=9).sum()),int(((norm>0)&(norm<=9)&same.all(axis=1)).sum()))
    return cache[st,x]
def test(z,v,ptr,step,budget,charge,taps,caseid):
    mask=(z[:,31]==1)&(v[:,6]==0)&(v[:,0]>=3)&(v[:,1]>=3)&(ptr==1)&(step==1)
    # Require five explicit regular AC entries followed by a regular DC query.
    at=np.flatnonzero(mask)
    a=np.flatnonzero((z[:,31]==1)&(v[:,6]==0)&(v[:,0]>=3)&(v[:,1]>=3)&(ptr==6)&(step==6))
    for d in range(5):
        j=a+d
        a=a[budget[j]-charge[j]>=8]
        assert np.all(ptr[a+d+1]==5-d)
    a=a+5
    assert np.all(mask[a])
    rows=a[:,None]-np.arange(6)
    assert np.all(step[rows]==ptr[rows]) and np.all(z[rows,31]==1)
    assert (z[rows,37].max(initial=0)<=17)
    assert np.all(z[rows,37][:,1:]+z[rows,57][:,1:]==z[rows,37][:,:-1])
    assert np.all(v[rows,6]==0)
    assert np.all(z[a,34:36]==1)
    xy=z[rows[:,1:],34:36]-1
    assert (np.sort(xy[:,:,0]*3+xy[:,:,1],axis=1)==np.array([1,2,3,4,6])).all()
    assert np.all(np.sort(np.minimum(taps[a],7),axis=1)==np.sort(charge[rows[:,1:]]-1,axis=1))
    a=a[(taps[a]<=7).all(axis=1)]
    raw=charge[a[:,None]+np.arange(-5,0)]-1
    assert np.all(np.sort(taps[a],axis=1)==np.sort(raw,axis=1))
    C=dict(dc_sig=len(at),complete=len(rows),eligible=len(a),flex=0,support=0,neighbors=0,
           low=0,same_support_low=0,d2=0,nearest_sum=0,all0=0,
           singleton1=0,singleton2=0,singleton3=0,singleton4=0,singleton5=0)
    profile_counts=np.zeros(9,dtype=int)
    for j,u in zip(a,raw):
        st=int(z[j-5,33]);x=tuple(map(int,u))
        assert idx(st,x)[1]==z[j,33] and budget[j]>=8
        if budget[j-5]<255: assert budget[j-5]-5-sum(x)==budget[j]
        n,k,dist,nn,ss=score(st,x)
        import extend
        profile_counts+=extend.classify(st,x)
        S,K,c=key(x)
        result=summary[(caseid['scope'],caseid['case'],caseid['qp'],caseid['frame'], S,K,c)]
        result[0]+=1
        result[1]+=sum(x[3:]);result[2]+=sum(t!=0 for t in x[3:])
        result[3]+=int(nn>0)
        result[4]+=int(ss>0)
        C['flex']+=n>=2; C['support']+=k>=2; C['neighbors']+=n-1
        C['low']+=nn>0;C['same_support_low']+=ss>0;C['d2']+=dist==2
        C['all0']+=not sum(x)
        if dist>0:C['nearest_sum']+=dist
        if sum(x)==1:C['singleton'+str(5-x.index(1))]+=1
    return dict(**caseid,**C,**dict(zip("width multi cross9 cross16 cross25 contrast9 cheaper9 equal9 bridge4nine".split(),profile_counts)))
