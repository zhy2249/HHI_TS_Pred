from harmonics import *
def triples(b,size,epOnly=True,reverse=False):
 r=field(b,size,1,int(epOnly))
 # Build count via the same formula on positive occupied entries. 4x4, 8x8 or the full block.
 h=dict(b);h['o']=np.abs(h['o'])
 count=field(h,size,1,int(epOnly))
 assert np.all((count-abs(r))%2==0) and np.all(count>=abs(r))
 return H(r),H(count)
H=lambda x:np.ascontiguousarray(x,'i4')
def table(i,size,only=True):
 b=batch(i);P,N=triples(b,size,only)
 k=(b['o']==0)&(N>0);u=b['u'][k];T=b['I'][u]
 return dict(i=i,size=size,w=b['w'][k],g=b['g'][k],P=P[k],N=N[k],d=b['err'][k],e=b['post'][k],raw=b['raw'][k],fr=b['p'][u],TU=u,In=T,group=b['j'][k]//16,all0=np.sum(b['o']==0),cells=len(b['o']))
opts=[('sum',0),('clip',0),('vote',0),('level',0),('sqrt',0),('share',0),('split',1),('split',2)]
def amp(a,key,k):
 p=a['P'];n=a['N'];m=abs(p);sign=np.sign(p)
 name,idx=key
 if name=='sum':coef=m*k[0]
 if name=='clip':coef=np.minimum(m,4)*k[0]
 if name=='vote':coef=(m>0)*k[0]
 if name=='level':coef=(m==n)*np.minimum(m,4)*k[0]
 if name=='sqrt':coef=(m*k[0])>>np.floor(np.log2(n)/2).astype(int)
 if name=='share':coef=(m*k[0])>>np.floor(np.log2(n)).astype(int)
 if name=='split':
  g=a['In'] if idx==1 else (m==n).astype(int)
  coef=np.minimum(m,4)*np.asarray(k)[g]
 # retained g is nominal half-step; integer shift, max quarter-step
 return sign*np.floor((np.minimum(64,coef)*a['g']+128)/256)
def sums(a,change,mask=True):
 t=a['w']*change*mask
 return np.array([t@(2*a[k]-change)for k in ['raw','d','e']])
def stat(i,size,only=True):
 a=table(i,size,only);A=[]
 for key in opts:
  name,d=key
  v=[0] if d==0 else [0,1]
  for cls in v:
   mask=True if not d else a['In']==cls if d==1 else (abs(a['P'])==a['N'])==cls
   for K in [0,1,2,3,4,6,8,12,16]:
    x=amp(a,key,[K,K]);z=sums(a,x,mask)
    A.append(dict(i=i,size=size,only=int(only),tag=name,part=d,idx=cls,k=K,raw=z[0],local0=z[1],post=z[2],live=int(np.sum(mask&(x!=0)))))
 return A
def fit(r,ii,size,opt,only=True):
 a=[q for q in r if q['i']in ii and q['size']==size and q['tag']==opt[0] and q['part']==opt[1] and q['only']==int(only)]
 y=[]
 for j in ([0,1]if opt[1]else[0]):
  scores=[]
  for K in [0,1,2,3,4,6,8,12,16]:
   u=[q for q in a if q['idx']==j and q['k']==K];assert len(u)==len(ii)
   scores.append((min(np.mean([q['local0']for q in u]),np.mean([q['post']for q in u])),-K))
  y.append(-max(scores)[1])
 return y
def pilot(i):
 return sum([stat(i,size)for size in (2,4,8,32)],[])
if __name__=='__main__':
 with ProcessPoolExecutor(3)as ex:r=sum(ex.map(pilot,ids('learn','select')),[])
 write('train',r)
 for s in (2,4,8,32):
  for opt in opts:
   k=fit(r,ids('learn'),s,opt)
   a=[q for q in r if q['tag']==opt[0]and q['size']==s and q['part']==opt[1] and q['k']==k[q['idx']]]
   print(s,opt,k,np.round(np.array([np.sum([[v['local0'],v['post']] for v in a if v['i'] in ii],axis=0)/len(ii) for ii in (ids('learn'),ids('select'))]).ravel(),7))
