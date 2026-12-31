"""Independent backward price pass. Starts from old arrays, no C++ or forward solver."""
from core import *
def column(i,h,w=12):
 a=0
 for l in range(4):
  if (h>>l)%2==0:continue
  s=4*i+l;x=(1+2*(s*5+s*s*2+s//4+3))%(1<<w)
  if l>=2:x-=1
  a^=x
 return a
def check(i):
 ref=[b for b in read(out/'frames.csv')if int(b['i'])==i and b['pool']=='B' and b['pick']=='first' and (b['N'],b['W'],b['KL'],b['beam'],b['window'])==('4','12','1','0','0')]
 ep=np.load(data/f'epq{i}.npy')
 z=np.load(out/f'proof{i}.npz')['steps'].T
 seen={};report=[];concrete=[]
 for r,v,c in visits(i):
  j=int(r[0])
  if j not in seen:seen[j]=(r,v[v[:,0]==1])
 assert len(seen)==len(ep)
 for row in ref:
  fr=int(row['fr']);ii=np.where(ep[:,0]==fr)[0]
  w=z[z[:,1]==fr];residual=0.;answer=0;reg=0;cnt=0
  acts=[];switch=0;forced=0;implicit=0
  for p,j in enumerate(ii):
   r,v=seen[j];c=v[:,7]/r[12]+v[:,8]/32768
   cost0=c.min();things=[];t0=int(np.argmin(c));cnt+=1
   for k in range(len(v)):
    label=int(v[k,1]+4*(v[k,4]&1)+8*(v[k,3]&1))
    if cnt<4:role=0
    elif v[k,4]<5:role=1
    elif v[k,6]==0 or (r[6] and v[k,9]<r[4]):role=2
    else:continue
    things.append((c[k]-cost0,role,label,k))
   role=min(things)[1]
   if role==2:cnt=0
   pool=[(column(p,h),diff,h,k)for diff,t,h,k in things if t==role]
   used=role==2;bit=int(ep[j,2])&1
   acts.append((pool,used,bit))
   if not len(w):continue
   tick=w[p];assert tick[3]==p and tick[4]==role
   a,d,h,k=next(x for x in pool if x[2]==tick[5])
   assert tick[7]==a and abs(tick[9]-(v[k,7]-v[t0,7])/r[12])<1e-7
   assert tick[10]==(v[k,8]-v[t0,8])/32768
   residual+=d;answer+=used;pre=reg;reg^=a
   if used:
    assert ep[j,1]>0 and reg%2==bit
    reg//=2;implicit+=v[k,6]>0
   switch+=k!=t0;forced+=min(things)[0]>1e-8
   if fr==0 and (p<20 or len(concrete)<60 and used):
    concrete.append(dict(i=i,frame=fr,p=p,tu=j,x=int(r[8]),y=int(r[9]),end=int(v[k,1]),K=int(v[k,4]),L=int(v[k,3]),oldEnd=int(v[t0,1]),phase=role,h=h,prior=pre,mask=a,read=bit if used else '-',next=reg,price=d))
  # Future price recurrence, project to low bits that can still be observed.
  future=np.zeros(1);width=0
  for choices,use,b in reversed(acts):
   width=min(12,width+int(use));states=np.arange(1<<width);goal=np.full(len(states),np.inf)
   if use:
    alt=np.full(len(states),np.inf);alt[b::2]=future[:len(states)//2];future=alt
   for m,x,_,_ in choices:
    np.minimum(goal,future[states^(m%len(states))]+x,out=goal)
   future=goal
  assert np.isfinite(future[0])==bool(float(row['feasible']))
  if len(w):
   assert len(w)==len(ii) and abs(residual-future[0])<1e-6
   assert abs(float(row['save'])-(max(0,answer-residual)-1))<1e-6
  report.append(dict(i=i,fr=fr,n=len(ii),feasible=int(bool(len(w))),offer=answer,active=int(float(row['enabled'])),hidden=int(float(row['gross'])),alteredAtSink=implicit,backward=future[0],forward=residual if len(w) else 'NA',switch=switch,forced=forced))
 return report,concrete
if __name__=='__main__':
 with ProcessPoolExecutor(3)as ex:r=list(ex.map(check,range(6)))
 write('certified',sum([q[0]for q in r],[]))
 write('trace',sum([q[1]for q in r],[]))
 print('ok')
