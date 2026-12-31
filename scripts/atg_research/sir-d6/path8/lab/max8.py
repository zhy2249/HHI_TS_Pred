from eight import *
import numpy as np,math,struct
sizes=(2,1,2,8)
slots=np.array([4,8,8,16,16,64]);scale=256*16/math.log(2.)
layouts=np.frombuffer((work8/'seed8.bin').read_bytes(),np.uint8).reshape(50,44)
def proposals(g,h,layout,size,cap=6):
 # Conditional projection under a local memory price. Final choice uses a common global budget.
 fee=slots[layout]*size
 valid=[j for j in range(len(g))if h[j,j]>0 and(j>=44 or j%2==0 or layout[j]!=layout[j-1])]
 H=h+np.eye(len(g))*4096
 options={};epochs={}
 def evaluate(p):
  if p in epochs:return epochs[p]
  j=list(p);a=H[np.ix_(j,j)]
  w=np.linalg.solve(a,g[j]);q=np.clip(np.rint(w*scale),-8191,8191).astype(int);u=q/scale
  merit=np.dot(g[j]-.5*a@u,u)/math.log(2.)-len(j)
  ans=(float(merit),sum(int(fee[k])for k in p),q)
  epochs[p]=ans;return ans
 def keep(s):
  v,c,q=evaluate(s)
  if v>0 and (c not in options or v>options[c][0]):options[c]=(v,s,q)
 for cost in [0,.05,.5,2.,8.,32.]:
  p=()
  for l in range(cap):
   choices=[tuple(sorted(p+(j,)))for j in valid if j not in p]
   if not choices:break
   p=max(choices,key=lambda v:evaluate(v)[0]-cost*evaluate(v)[1])
   keep(p)
 for j in valid:keep((j,))
 return options
def select(tables,budget):
 dp={0:(0.,[])}
 for t,table in enumerate(tables):
  u=dict(dp)
  for remaining,(v,o)in dp.items():
   for c,(val,k,g) in table.items():
    b=remaining+c
    if b>budget:continue
    if b not in u or v+val>u[b][0]:u[b]=(v+val,o+[(t,k,g)])
  dp={};high=-1
  for n in sorted(u):
   if u[n][0]>high:dp[n]=u[n];high=u[n][0]
 return max(dp.values())
def fit():
 arr=np.fromfile(work8/'unified8.raw',np.float64).reshape(2,50,75,74).sum(0)
 old=np.fromfile(work8/'joint8.raw',np.float64).reshape(2,50,4,45,44).sum(0)
 assert np.array_equal(arr[:,:44,:44],old[:,0,:44,:])and np.array_equal(arr[:,74,:44],old[:,0,44,:])
 H=arr[:,:74];H=H+np.tril(H,-1).transpose(0,2,1)
 feats=np.concatenate([layouts,np.full((50,30),5)],axis=1)
 codes=[];desc=[];buf=bytearray()
 for cap in [2,4,6]:
  opt=[proposals(arr[t,74],H[t],feats[t],2,cap)for t in range(50)]
  for budget in [1024,4096,8192,16384]:
   score,which=select(opt,budget);pack=[[]for _ in range(50)];i=len(desc);off=0;old=0
   for t,keys,w in which:
    for j,a in zip(keys,w):
     k=j//2 if j<44 else 22+j-44
     old+=int(k>=22);layout=int(feats[t,j]);n=int(slots[layout])
     pack[t].append((k,layout,int(a),off))
     codes.append(dict(id=i,cap=cap,budget=budget,tag=t,key=k,layout=layout,weight=a,start=off,n=n));off+=n
   for z in pack:
    buf.extend(struct.pack('<H',len(z)))
    for row in (z+[(0,0,0,0)]*6)[:6]:buf.extend(struct.pack('<BBhH',*row))
   desc.append(dict(id=i,cap=cap,budget=budget,used=off*2,old=old,keys=sum(len(z)for z in pack),estimate=score))
   print(i,cap,off*2,old,round(score))
 with (work8/'unified8.bin').open('wb')as f:f.write(buf);f.flush();os.fsync(f.fileno())
 save8('union_routes',codes);save8('union_plans',desc)
if __name__=='__main__':fit()
