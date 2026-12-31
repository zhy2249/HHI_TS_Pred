from collections import defaultdict
from angular import *
from itertools import product
acts=np.array([0,8,10,11,12,13,14])
def capture(k,fin=False):
 p=R/'orb_eval'/k;d=R/'orbit'/k;cache=p/'joint.npz'
 if fin:
    assert sha(p/'stream.bin')==cat[k]['sha256']==jsonfile(p/'receipt.json')['hash']
    assert sha(p/'shadow.csv')==jsonfile(p/'receipt.json')['shadow']
    assert sha(d/'costs.csv')==jsonfile(d/'receipt.json')['cost']
    if cache.exists():
       a=np.load(cache);return a['v']
 c=np.loadtxt(d/'costs.csv',delimiter=',',skiprows=1)
 sizes=np.loadtxt(d/'sizes',dtype=int)
 chains=np.r_[0,np.cumsum(sizes)]
 f=(p/'shadow.csv').read_bytes().splitlines(keepends=True)
 v=np.loadtxt(f[1:]if f[-1].endswith(b'\n')else f[1:-1],delimiter=',',ndmin=2)
 ix=np.flatnonzero(v[:,4]==0)
 g=defaultdict(set)
 for j in ix:
    t=int(v[j,0]);n=sizes[t-1]
    if j+n>len(v):
       assert not fin;break
    rr=v[j:j+n];h=c[chains[t-1]:chains[t]]
    assert np.array_equal(h[:,16],rr[:,6])and np.array_equal(h[:,15],rr[:,2])and rr[-1,4]==n-1
    g[t].add(tuple(rr[:,5]))
 table=[]
 for t,values in g.items():
    h=c[chains[t-1]:chains[t]]
    orig=h[0];cand=h[1:];b=np.array(list(values),float)
    assert np.array_equal(cand[:,11].reshape(-1,7),np.tile(acts,(len(cand)//7,1)))
    mat=b[:,1:]/orig[15]+cand[:,14]
    opt=mat[:,::7].min(1)
    # one scalar per entry, actual price averaged over distinct repeated observations
    gains=opt[:,None]-mat
    table.append(np.column_stack((cand,gains.mean(0),gains.min(0),gains.max(0),b[:,1:].mean(0),np.full(len(cand),len(values)))))
 if fin:assert len(g)==len(sizes)
 y=np.vstack(table)
 if fin:np.savez_compressed(cache,v=y)
 return y
def collapse(x,kind='mean'):
 g={'mean':26,'worst':27,'best':28}[kind]
 key,idx=np.unique(x[:,0],return_inverse=True)
 a=np.full((len(key),len(acts)),-1.e7)
 np.maximum.at(a,(idx,np.searchsorted(acts,x[:,11].astype(int))),x[:,g])
 z=x[(x[:,11]==0)&(x[:,24]==-1)];z=z[z[:,0].argsort()];assert np.array_equal(z[:,0],key)
 return a,z
def screen(k,x):
 val,z=collapse(x)
 print(k,'blocks',len(z),'fixed',np.round(val.sum(0)))
 K=z[:,8];L=z[:,9];n=z[:,4]*z[:,5];q=z[:,6];nt=z[:,19]
 for name,c in [('type',np.where(nt==0,0,np.where(nt<4,1,2))),('area',np.digitize(n,[32,128,512])),('K',np.digitize(K,[2,4,8,16,32])),('last',np.digitize(L,[1,5,16,48,96])),('K/n',np.digitize(K/n,[.02,.0625,.125,.25,.5])),('q',q),('K/L',np.digitize(K/(L+1),[.25,.5,.75]))]:
    n=0
    for a in np.unique(c):
       b=val[c==a].sum(0)
       n+=max(b)
       if name in ['K/n','last','type']:print(name,int(a),sum(c==a),np.round(b).astype(int))
    print('best',name,round(n,1))
if __name__=='__main__':
 for k in keys:screen(k,capture(k,'final'in sys.argv))
