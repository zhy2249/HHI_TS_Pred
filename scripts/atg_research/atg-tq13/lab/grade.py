from array13 import *
import sys
dll=ct.CDLL(str(root/'lab/price13.so'));fn=dll.grades;fn.restype=None
def make(b,carry=0,span=4,trust=0,start=32,fixed=None):
 x=None
 if fixed is None:fixed=int(b.view>0)
 if b.view:x=F(load(b.i,2 if b.view==1 else 1)[0]*np.sign(b.o))
 t=b.x if not b.view else F(b.x*np.sign(b.o))
 result=np.full((len(b.l),123),1.e50)
 fn(len(b.l),*ptr(b.l,t,b.o,b.w,b.d,b.k,b.r),fixed,carry,span,ct.c_double(trust),start,None if x is None else ct.c_void_p(x.ctypes.data),ct.c_void_p(result.ctypes.data))
 return result
def scored(b,v,name,rule,price='old',ver='free',start=32,include=None):
 mask=b.l>=start
 if include is not None:mask=mask&include
 z=v[mask,:120].reshape(-1,24,5);poc=b.p[mask]
 baseline=z[:,:8,0].argmin(1);idx=np.arange(len(z));a=z[idx,baseline]
 fee=np.zeros(24);slot=np.arange(24)%8;layer=np.arange(24)//8
 if rule=='full':
  fee=np.where(layer==0,1.,2.)
 elif rule=='ideal':pass
 else:
  labels=np.array([int(t)for t in rule]);free=labels[slot]
  fee=np.where((layer==0)|((layer==1)&(free==1))|((layer==2)&(free==3)),(free>0).astype(float),1e50)
 j=z[:,:,0]+fee[None,:];which=j.argmin(1);u=z[idx,which];paid=fee[which];saving=a[:,0]-u[:,0]-paid
 before=a[:,2]-u[:,2]-paid;coarse=(which>=8)
 assert np.all(a[:,0]<1e40)and np.all(u[:,0]<1e40)
 # fixed q price for current vs corresponding scale is available in the matched score.
 cond=a[:,0]-u[:,3]
 assert np.max(abs(a[:,0]-a[:,3]),initial=0)<1e-5 and np.max(cond,initial=0)<1.e-5 # real candidate pool nested
 def pc(t):return pct(b.i,np.sum(t))
 r0=pc(a[:,1]-u[:,1])
 return dict(i=b.i,case=row(b.i)['case'],view=b.view,name=name,price=price,branch=ver,start=start,n=len(a),all=len(v),coverage=pc(mask),scaled=coarse.sum(),charge=pc(paid),gain=pc(saving),R=r0,D=pc(saving+paid)-r0,first=pc(saving[poc==0]),later=pc(saving[poc!=0]),post=pc(before),scale=pc(u[:,3]-u[:,0]),regret=-pc(cond),L64=pc(saving[b.l[mask]>=64]),win=pc(np.maximum(0,saving)),loss=pc(np.minimum(0,saving)),revised=int((u[:,4]>0).sum()),calls=int(v[mask,120].sum()))
def study(i,mini=False):
 a=[]
 for view in [0]if i<6 else [0,1]:
  for k in ['old','iso','fixed'] if not mini else ['old']:
   b=Batch(i,view,k)
   v=make(b)
   for name,rule in [('T32','13001313'),('S32','13131313'),('S4','13101310'),('E32','11111111'),('F32','33333333'),('EP','full'),('free','ideal')]:
    a.append(scored(b,v,name,rule,k))
   if k=='old':
    if not mini:
     for carry,name in [(1,'C32'),(2,'K32')]:a.append(scored(b,make(b,carry),name,'13001313'))
     v1=make(b,span=8);sel=b.l>=32
     assert np.allclose(v[sel,:120:5],v1[sel,:120:5],atol=1e-7)
     for t in [0.5,1.5]:a.append(scored(b,make(b,trust=t),'T32','13001313',k,'debit'+str(t)))
     a.append(scored(b,make(b,fixed=2),'T32','13001313',k,'anchor'))
 return a
if __name__=='__main__':
 m='mini'in sys.argv
 ii=ids('learn')+list(range(4))if m else list(range(32))
 with ProcessPoolExecutor(4)as ex:r=list(ex.map(study,ii,[m]*len(ii)))
 q=sum(r,[]);write('grade_mini' if m else 'grade',q)
 for v,which in [(0,list(range(4))),(0,ids('learn')),(1,ids('learn'))]:
  sel=[x for x in q if x['view']==v and x['i'] in which and x['branch']=='free'and x['price']=='old']
  for name in ['E32','S4','S32','T32','EP','free']:
   vals=[x for x in sel if x['name']==name]
   print(v,len(which),name,np.mean([[z[k]for k in ['coverage','charge','gain','post','scale','regret']]for z in vals],0).round(5))
 if not m:
  for view in (0,1):
   groups0=average([x for x in q if x['view']==view],f'scores{view}',['name','price','branch'],['gain','post','R','D','charge','coverage','regret','scale','win','loss','first','later'])
