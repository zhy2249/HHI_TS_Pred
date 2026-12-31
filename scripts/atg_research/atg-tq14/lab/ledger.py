from dataset import *
import sys
class Panel:
 def __init__(self,i):
  f=np.load(data/f'rows{i}.npz');v=f['a'];self.meta=f['m']
  self.t,self.fr,self.state,self.mode,self.n,self.off,self.count=self.meta[:,:7].astype('i8').T
  self.lam,self.w=self.meta[:,7:9].T
  self.i=i;self.owner=o=np.repeat(np.arange(len(self.t)),self.count);self.index=np.arange(len(o));self.factor=100/bits(i)
  self.f,self.s,self.j,self.margin,self.gap,self.L,self.K,self.H,self.M,self.raw,self.D,self.R,self.low,self.high,self.change,self.mag,self.rem,self.rice=v
  self.J=(self.D[self.off][o]-self.D)/self.lam[o]+(self.R[self.off][o]-self.R)/32768
  self.Jraw=(self.raw[self.off][o]-self.raw)/self.lam[o]+(self.R[self.off][o]-self.R)/32768
  self.mask=(self.M>0);self.same=self.mask&(self.state[o]==self.s)
  self.local=(self.low//16==self.high//16)
  self.fixed=self.L==self.L[self.off][o]
  self.dk=self.K-self.K[self.off][o]
  self.up=(self.H+self.dk)//2;self.down=(self.H-self.dk)//2
  self.plus=(self.up>0)&(self.down==0);self.minus=(self.up==0)&(self.down>0)
  self.exchange=(self.up>0)&(self.down>0);self.amp=(self.H==0)
  assert np.allclose(np.bincount(self.t,self.w),1) and np.all(self.J[self.off]==0) and np.all(self.low[self.mask]>=0)
  assert not np.any(self.same&(self.M==1)&(self.H>1))
 def pc(self,v):return self.factor*float(self.w@v)
 def choose(self,flag,score=None):
  g=self.J if score is None else score
  x=np.where(flag,g,0.);a=np.maximum.reduceat(x,self.off)
  pos=np.minimum.reduceat(np.where(x==a[self.owner],self.index,len(x)),self.off)
  # zero means the original word, including ties
  return np.where(a>1e-10,pos,self.off)
 def report(self,name,mask,score=None):
  z=self.choose(mask,score);j=self.J[z];r=(self.R[self.off]-self.R[z])/32768
  counts=np.add.reduceat(mask.astype(int),self.off)
  m=lambda x:self.pc(j*x)
  return dict(i=self.i,rule=name,n=int(self.w.sum()+.5),available=self.w@(counts>0),trials=self.w@counts/self.w.sum(),gain=self.pc(j),D=self.pc(j-r),R=self.pc(r),raw=self.pc(self.Jraw[z]),first=m(self.fr==0),later=m(self.fr!=0),wins=self.w@(j>1.e-10),failure=self.w@(j< -1.e-10),same=m(self.same[z]),onegroup=m(self.local[z]),sameL=m(self.fixed[z]),move=m(self.exchange[z]),drop=m(self.minus[z]),add=m(self.plus[z]),pure=m(self.amp[z]),variableK=m(self.dk[z]!=0),Kplus=m(self.dk[z]>0),Kminus=m(self.dk[z]<0),one=m(self.M[z]==1),both=m((self.H[z]>0)&(self.H[z]<self.M[z])),intraRisk=m(self.change[z]>0))
def study(i):
 b=Panel(i);q=[];W=[]
 for m in [3,5]:
  pool=b.f<=m;base=b.same&pool;group=base&b.local;support=b.H>0
  z={'all':pool&b.mask,'terminal':base,'CG':group,'CGfixedL':group&b.fixed,'CGmove':group&b.exchange,'CGamp':group&~support,'CGsupp':group&support,'CGK':group&(b.dk!=0),'CGsameK':group&(b.dk==0),'CGmixed':group&support&(b.M>b.H),'within3':group&(b.high-b.low<=2),'within5':group&(b.high-b.low<=4),'width8':group&(b.high-b.low<=7),'CGend':group&(b.low==0),'CGinside':group&(b.low>0),'CGpair':group&(b.M<=2),'CGsafe':group&b.fixed&(b.low>0)&(b.high<b.L),'anyK':base&(b.dk!=0),'anyMove':base&b.exchange,'crossCG':base&~b.local,'terminalFix':base&b.fixed,'terminalNoK':base&(b.dk==0),'terminalNoMove':base&~b.exchange}
  for k,mask in z.items():q.append(b.report(f'{m}_{k}',mask))
  for fee in [0.,.05,.1,.25,.5,1]:
   for label,v in [('cg',group),('tu',base)]:
    r=b.report(f'{m}_{label}',v,b.J-fee)
    W.append(dict(i=i,pool=m,scope=label,fee=fee,win=r['wins'],gross=r['gain'],net=r['gain']-b.factor*fee*r['wins']))
 return q,W
if __name__=='__main__':
 ii=range(6)if 'all'in sys.argv else range(4)
 with ProcessPoolExecutor(3)as e:z=list(e.map(study,ii))
 a=sum([r[0]for r in z],[]);write('old',a);write('tax',sum([r[1]for r in z],[]))
 def summary(v):
  for row in zip(*v):
   if row[0]['rule'].split('_')[1]in ['all','terminal','CG','CGfixedL','CGsafe','CGK','CGmove','CGsupp','within3','CGpair','terminalNoK']:
    print(row[0]['rule'],np.mean([[r[k]for k in 'trials gain D R first sameL move variableK pure'.split()]for r in row],0).round(5))
 summary([t[0]for t in z])
