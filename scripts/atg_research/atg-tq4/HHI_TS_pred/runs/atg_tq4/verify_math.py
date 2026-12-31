import numpy as np, itertools,math,json
from pathlib import Path
rng=np.random.default_rng(301)
def mark(v,s,L):
 a,d=divmod(v-7,16)
 return [0,1,2,6][d%4 if (s if a==0 else L)else d//4]
def code(n):
 if n==0:return '0'
 if n<=6:return '11'+format(n-1,'03b')
 return '11'+format(6+int(n>=23),'03b')+format((n-7)%16,'04b')
def verify():
 stats={}
 z=[code(n)for n in range(39) if n!=5]+['10']
 assert not any(i.startswith(j) for i in z for j in z if i!=j)
 stats['symbol_count']=len(z);stats['kraft']=sum(2.**(-len(i))for i in z)
 assert stats['kraft']<1.
 for c in range(7,39):
    for e in [False,True]:
        for t in [False,True]:
            g=mark(c,e,t)
            assert g in (0,1,2,6)
 stats['mark_tests']=128
 def delta(x):return x@x
 drift=0;cases=0
 for n in [1,2,3,8,16,64]:
    for _ in range(256):
       v=rng.integers(1,33,n).astype(float)
       v[0]=2*np.ceil(v[0]/2);a=1/8;e=np.zeros_like(v);e[0]=1
       h=-a*e;d=h-v*(h@v)/(v@v)
       assert abs(v@d)<1.e-11
       assert abs(delta(v+d)-delta(v)-delta(d))<1.e-9
       assert abs(delta(d)-a*a*(1-v[0]**2/delta(v)))<1.e-11
       u=np.sqrt(delta(v)/delta(v+h))*(v+h)
       assert abs(delta(v)-delta(u))<1.e-9
       beta=float(rng.uniform(0,1))
       s=np.clip(v@h/(v@v),-beta,beta)
       w=h-s*v
       score=lambda p:delta(p-h)+2*beta*abs(v@p)
       for offset in [d,h,np.zeros_like(d),w+rng.normal(size=n)*1.e-4]:
          assert score(w)<=score(offset)+1.e-9
       if abs(v@np.rint(32*d))>1.e-6:drift+=1
       cases+=1
 stats.update(real_trials=cases,integer_radial_drift=drift)
 # Ordered picture with two spatial cells and two candidate-dependent leaves.
 brute=0
 for _ in range(96):
    price=rng.integers(-10,20,size=(2,3,3,3))
    gate=rng.integers(2,size=(2,3,3))
    f=list(itertools.product(range(3),repeat=2))
    def costs(k,m):return [min(price[k,i,q,m[gate[k,i,q]]] for q in range(3))for i in range(3)]
    leaf=np.array([[sum(costs(k,m))+5 for m in f]for k in range(2)])
    dp=min(min((leaf[0]+leaf[1]-5)),2+leaf[0].min()+leaf[1].min())
    joint=min([sum(costs(0,m)+costs(1,m))+5 for m in f]+[12+sum(costs(0,m)+costs(1,l))for m,l in itertools.product(f,repeat=2)])
    assert dp==joint;brute+=1
 stats['oracle_trees']=brute
 x=np.array([16,8,8,4],int);d=1;h=round(int(x@x))
 print('toy',x,h,[int((d*int(x[0])*int(t)+h//2)//h)for t in x])
 print(json.dumps(stats,sort_keys=True))
 return stats
if __name__=='__main__':verify()
