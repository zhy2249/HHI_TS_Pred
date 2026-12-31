from core import *
def targets(i):
 r=Q(i);name=r['case'];folder=P(os.environ['Q'])/'anchors'/name
 p=P(os.environ['D'])/'data'/name
 assert sha(folder/'region.bin')==r['sha_region']
 assert sha(P(os.environ['Q'])/'../../cfg/encoder_lowdelay_nx2High.cfg')==r['cfg']
 a=np.fromfile(folder/'region.bin','<i4')
 sign={};chk=0;miss=0
 if (p/'sign.bin').exists():
  hdr=js(p/'start.json')
  hdr["cost"]=sha(p/"sign.bin");assert hdr["cost"] in (P(os.environ["S"])/"results/atg_sir_shared/catalog.csv").read_text()
  assert hdr['stream']==r['stream']and hdr['reference']==r['reconstruction']and hdr['cost']==sha(p/'sign.bin')
  z=np.fromfile(p/'sign.bin','<i4');k=0
  while k<len(z):
   key=tuple(z[k:k+5]);n=int(z[k+5]);assert key not in sign
   sign[key]=z[k+6:k+6+n];k+=6+n+(1<<n)
  assert k==len(z)
 j=0;ls=[];row=0
 while j<len(a):
  h=a[j:j+16];w,b=h[3:5];j+=16;m=a[j:j+7*w*b].reshape(-1,7);j+=len(m)*7
  cap=4 if 1<=h[15]<=3 else 8
  y=m[:,6][::-1];x=y[m[y,3]!=0]
  pred=(x%w<min(cap,max(4,w//2)))&(x//w<min(cap,max(4,b//2)))
  sched=sorted(x[pred],key=lambda v:-abs(m[v,3]))
  if sign or i<4:
   old=sign.pop(tuple(h[:5]),[])
   if not np.array_equal(sched[:4],old): miss+=1
   else:chk+=1
  raw=np.r_[x[~pred],np.array(sched[4:],int)]
  roles=m[raw,3]<0
  assert len(roles)==len(x)-min(4,len(sched))
  ls.append([h[0],len(roles),sum(int(v)<<k for k,v in enumerate(roles[:12])),int(h[15]),int(h[1]),int(h[2])])
 assert not miss,(miss,chk)
 assert len(ls)==int(r['tu'])
 np.save(data/f'epq{i}.npy',np.array(ls,'i4'))
 print(i,len(ls),chk,miss)
 return dict(i=i,matched=chk,ep=sum(v[1]for v in ls),sites=len(ls),sha=hdr['cost']if i<4 else 'derived')
if __name__=='__main__':write('active',[targets(i)for i in range(6)],data)
