from nineteen import *
from collections import defaultdict
def rules():
 tr=tab19('train_scores')
 sums=defaultdict(lambda:[0.,0.])
 for x in tr:
  if x['kind']!='1':continue
  i=int(x['id']);t=i//64;k=(i//8)%8;r=i%8
  if t in (37,38)or not float(x['first']):continue
  w=sums[t,r]
  w[0]+=float(x['visits'])*.5;w[1]+=float(x['div'])*.5
 # limit decisions to path starts. Same lookup for every stream and both configurations.
 entries=[(t,r,n,d,d/n)for(t,r),(n,d)in sums.items()if n>.003]
 entries.sort(key=lambda z:z[-1]);plan={};s=0.;u=0.;a=0
 for j,(t,r,n,d,v)in enumerate(entries):
  s+=n;u+=d
  if a<3 and s>=[8,16,25][a]:
   a+=1
   print('policy',a,round(s,3),round(u,6))
   plan['cut'+str(a)]=[(t,r)for t,r,*w in entries[:j+1]]
 plan['sparse']=[(31,j)for j in range(5)]
 plan['task33']=[(33,j)for j in range(8)]
 out=[];dest=work19/'rules.dat'
 with dest.open('wb')as f:
  for name,active in plan.items():
   m=bytearray(49)
   for t,r in active:m[t]|=1<<r
   f.write(m)
   out.append(dict(label=name,policy=len(out),n=len(active),mask=m.hex()))
  f.flush();os.fsync(f.fileno())
 save19('policies',out)
 save19('units',[dict(task=t,bucket=r,coverage=n,divergence=d,slope=v)for t,r,n,d,v in entries])
if __name__=='__main__':rules()
