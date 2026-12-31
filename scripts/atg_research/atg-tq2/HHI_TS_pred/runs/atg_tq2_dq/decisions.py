from data import *
import numpy as np
import itertools
f=np.array(list(itertools.product(range(4),repeat=4)))
def load(k):
    p=R/'observe'/k
    assert sha(p/'costs.csv')==json.loads((p/'receipt.json').read_text())['table']
    a=np.genfromtxt(p/'costs.csv',delimiter=',',names=True)
    assert len(a)%20==0
    a=a.reshape(-1,4,5)
    assert (a['id']==np.arange(1,len(a)+1)[:,None,None]).all()
    assert (a['phase']==np.arange(4)[None,:,None]).all()
    assert (a['sy'][:,:,1:]==np.arange(4)[None,None,:]).all()
    assert np.max(np.abs(a['cost']-a['dist']/a['lambda']-a['bits']))<1e-7
    return a
def work(a,extra):
    old=a['cost'][:,0,0]
    C=a['cost'][:,:,1:].copy()
    if extra:
        i=a['sy'][:,0,0].astype(int)
        C[np.arange(len(a))[:,None],np.arange(4)[None,:],i[:,None]]=np.minimum(C[np.arange(len(a))[:,None],np.arange(4)[None,:],i[:,None]],a['cost'][:,:,0])
    current=C[:,0,:].min(1)
    free=C.min((1,2))
    scores=C[:,f,np.arange(4)].min(2)
    return old,C,current,free,scores
def tag(v):return ''.join(str(int(z))for z in v)
def show(tags,extra):
    allgain=0
    for k in selected(tags):
        a=load(k);old,C,current,free,scores=work(a,extra)
        sc=int(cat[k]['bits'])
        gain=(current[:,None]-scores).sum(0)/sc*100
        allgain=allgain+gain
        print(k,len(a),round(100*(old-current).sum()/sc,4),'free',round(100*(current-free).sum()/sc,4),'fixed',np.around(gain[::85],4),'best',tag(f[gain.argmax()]),round(gain.max(),5),'positive',int((gain>0).sum()))
    return allgain/len(list(selected(tags)))
if __name__=='__main__':
 for extra in (True,False):
   x=show(sys.argv[1:]or['main'],extra);ix=np.argsort(-x)
   print(extra,[(tag(f[j]),round(float(x[j]),5))for j in ix[:8]])
