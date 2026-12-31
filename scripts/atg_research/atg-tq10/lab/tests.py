from validate import *
from choose import apply
from atoms import compute_atoms
import pool,math
def brute(p,h,mode,k,q):
 # Four slots, first two rotations belong to the upper and lower pair. Exhaust all finite magnitude vectors.
 step=h[0];size=int(h[2]);assert size==4
 u=[];r=[]
 for j,L in ((0,q),(2,k)):
  a=2*math.atan(L/64);c=math.cos(a);s=math.sin(a)
  x=p[j,0];y=p[j+1,0];u.extend([x*c+y*s,y*c-x*s])
 for j,x in enumerate(u):
  start=int(abs(x)/(2*step))
  values=sorted(set(range(1,4))|set(range(max(4,start-3),start+5))|{abs(int(p[j,3]))})
  if mode=='fixed'and not p[j,9]:values=sorted(set(values)|{0})
  else:values=[z for z in values if z]
  r.append(values)
 ans=np.full((2,4),1e60);n=0
 for row in it.product(*r):
  n+=1;v=0.;s=int(h[3]);t=0
  for j in range(3,-1,-1):
   m=row[j];a=p[j];code=2*m-(s&1)if m else 0
   d=math.floor(code*step+.5);e=math.floor((code+1)*step+.5)
   y=((1024-(63//code))*d+(63//code)*e)//1024 if m else 0
   v+=h[1]*(abs(u[j])-min(32767,y))**2+rate[s,int(a[5]),min(15,m)]+(2*math.log2(m/15)if m>15 else 0)
   s=((s%2)*2)+(s//2^(m%2));v+=a[10+s]
   if j>1:t^=m%2
   for _ in range(int(a[6])):s=(s//2)+2*(s%2)
   if j==2:mid=s
  ans[t,mid]=min(ans[t,mid],v)
 return n,ans
def compare():
 count=cases=0
 for mode in ['fixed','occupied']:
  for i in [8,19,26,30,31]:
   p,h=get(i,mode);big,bh=pool.large(i,mode)
   idx=np.where((h[:,2]==4)&(bh[:,2]==4))[0][:3]
   if len(idx)==0:continue
   pp=p[idx];hh=h[idx]
   assert np.array_equal(pp[:,:4],big[idx,:4])
   A=matrices(pp,hh,mode,t=[0,4,-8])
   C,D=pool.collective(big[idx],bh[idx],mode,tv=[0,4,-8],schemes=[9])
   for j,(u,v)in enumerate(zip(pp,hh)):
    for a,b in ((0,0),(4,-8)):
     n,x=brute(u,v,mode,a,b);count+=n;cases+=1
     r=C[j,0,int(a!=0)]+D[j,2*int(b!=0)]
     t=A[j,int(a!=0),:,0]+A[j,2*int(b!=0),:,1]
     assert np.allclose(r.clip(max=1.e20),x.clip(max=1.e20),atol=1.e-6,rtol=1.e-10)
     assert np.allclose(t.clip(max=1.e20),x.min(0).clip(max=1.e20),atol=1.e-6,rtol=1.e-10)
   for sub in (1,2):
    a0,c0,z0=compute_atoms(pp,hh,mode,sub,sh=np.array([[0,0],[0,4]]),exact=0)
    assert np.abs(np.minimum(a0[:,:,0].min(1),c0)-z0).max()<1e-6
 print('four slots',cases,'words',count)
def test_points():
 z=read(out/'points.csv');me=read(out/'summary.csv');mx=0
 for t in z:
  a=lambda k:float(t[k])
  assert abs(a('gain')-a('oldClass')-a('reselect'))<1.e-8
  assert abs(a('gain')-a('first')-a('later'))<1.e-8
  assert abs(a('gain')-a('plus')-a('loss'))<1.e-8
  assert a('free')>=max(0,a('gain'))-1.e-7
 for t in read(out/'exact_bound.csv'):
  assert float(t['upper'])>=float(t['achieved'])-1.e-10
  assert abs(int(t['numerator'])/int(t['denominator'])-float(t['upper']))<1.e-9
 assert sum(int(t['count'])for t in read(out/'repeat.csv'))==682947540
 for v in read(out/'path.csv'):
  if v['name']!='X2':continue
  a=next(t for t in z if t['method']=='X2'and t['i']==v['i'])
  assert abs(float(v['diff'])-float(a['gain']))<2e-7
 print('point accounting, amplitudes, terminal bound and crosschecks OK')
if __name__=='__main__':compare();test_points()
