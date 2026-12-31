from census import *
def code(t):
 # renumber last two suffixes in six case to pair (2,4) or (3,5)
 return np.where(t<4,t,t-2)
def par(x):return (x^(x>>1)^(x>>2)^(x>>3))&1
def label(x,model):
 i,j=model;return par(x&i)+2*par(x&j)
codes={'exit':(1,2),'kL':(4,8),'mix':(5,10),'cross':(9,6),'dense':(13,11)}
def change(h,u,key):
 d=h^u
 if key=='short':return np.where(d==0,1,np.where(d==1,0,-1))
 if key=='hard':return np.where(d==0,2,-1e12)
 if key=='one':return np.where(d%2==0,1,-1e12)
 if key=='onehi':return np.where(d<2,1,-1e12)
 if key=='raw':return d*0+2
 raise ValueError(key)
def qdata(i,pool):
 a=np.load(data/f'head{i}.npz')['a']
 f=np.load(data/f'audit{i}.npz');m=f['meta'];pv=f['pool'].T
 j=m[:,0].astype(int);k=a[j,15]-5
 own=np.repeat(np.arange(len(m)),m[:,11].astype(int))
 v= (k[own]>=0) & ((pv[:,0]==1)if pool=='four'else True)
 u=own[v];z=pv[v];ix,st,n=np.unique(u,return_index=True,return_counts=True)
 v=m[ix];O=np.repeat(np.arange(len(ix)),n)
 assert np.all(np.add.reduceat((z[:,6]==0).astype(int),st)==1)
 Q=z[:,7]/v[O,12]+z[:,8]/32768
 word=z[:,1]+4*(z[:,4]%2)+8*(z[:,3]%2)
 return v,z,O,st,n,Q,word,code(k[ix])
def calc(i,pool):
 v,z,O,st,n,Q,word,t=qdata(i,pool)
 best=np.minimum.reduceat(Q,st)
 def choose(C):
  a=np.minimum.reduceat(C,st);j=np.minimum.reduceat(np.where(C==a[O],np.arange(len(O)),len(O)),st)
  return j
 j=choose(Q);w=v[:,13];fr=v[:,1];k=z[:,4];g=read(data/'inputs_q.csv')[i];fb=int(next(x for x in read(data/'short_frames.csv')if int(x['i'])==i and x['poc']=='0')['bits'])
 pct0=lambda y:100*(y@w)/int(g['totalBits']);fp=lambda y:100*((y*(fr==0))@w)/fb
 rows0=[]
 for key,c in codes.items():
  h=label(word,c)
  for N in [7,12,16,24,32]:
   for method in ['short','one','onehi','hard','raw']:
    diff=np.where(k>=N,change(h,t[O],method),0)
    l=choose(Q-diff);value=diff[l]+best-Q[l];bad=diff[l]<-1e8
    ok=~bad;g0=pct0(np.where(ok,value,0));same=np.where(bad,0,diff[j])
    gain=diff[l];dk=(gain!=0)
    rows0.append(dict(i=i,pool=pool,key=key,K=N,method=method,tu=w.sum(),enabled=w@(k[j]>=N),feasible=int(ok.sum()),failed=int(bad.sum()),net=g0 if not bad.any()else '',freeFallback=g0,first=fp(np.where(ok,value,0)),paid=pct0(np.where(ok,gain,0)),penalty=pct0(np.where(ok,Q[l]-best,0)),old=pct0(same) if method=='short'else '',switch=w@(ok&(l!=j)),moves=pct0(np.where(ok,np.maximum(value,0),0)),loss=pct0(np.where(ok,np.minimum(value,0),0))))
 return rows0
if __name__=='__main__':
 with ProcessPoolExecutor(4)as ex:
  r=sum(ex.map(calc,list(range(6))*2,['four']*6+['many']*6),[])
 write('q',r)
 for pool,name in it.product(['four','many'],['raw','short','one','hard']):
  for key in ['exit','mix']if name!='raw'else ['exit']:
   a=[t for t in r if (t['pool'],t['method'],t['key'],t['K'])==(pool,name,key,7)]
   print(pool,name,key,sum(x['failed'] for x in a),np.round([np.mean([v[k]for v in a])for k in ['freeFallback','first','paid','penalty','moves']],5))
