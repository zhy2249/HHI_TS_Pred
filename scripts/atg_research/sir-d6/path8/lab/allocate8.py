from eight import *
import numpy as np,math,struct
sizes=(2,1,2,8)
slots=np.array([4,8,8,16,16,64]);scale=256*16/math.log(2.)
layouts=np.frombuffer((work8/'seed8.bin').read_bytes(),np.uint8).reshape(50,44)
def proposals(g,h,layout,size,cap=6):
 # Conditional projection under a local memory price. Final choice uses a common global budget.
 fee=slots[layout]*size
 valid=[j for j in range(44)if h[j,j]>0 and(j%2==0 or layout[j]!=layout[j-1])]
 H=h+np.eye(44)*4096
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
 arr=np.fromfile(work8/'joint8.raw',np.float64).reshape(2,50,4,45,44).sum(0)
 H=arr[:,:,:44,:];H=H+np.tril(H,-1).transpose(0,1,3,2)
 records=[];plans=[];buf=bytearray()
 for k,size in enumerate(sizes):
  opts=[proposals(arr[t,k,44],H[t,k],layouts[t],size)for t in range(50)]
  for budget in (256,1024,4096,16384):
   score,plan=select(opts,budget);offset=0
   spec=[[]for t in range(50)]
   n=len(plans)
   for t,keys,w in plan:
    for j,a in zip(keys,w):
     l=int(layouts[t,j]);m=int(slots[l]);spec[t].append((j//2,l,int(a),offset))
     records.append(dict(id=n,kind=k,budget=budget,role=t,key=j//2,layout=l,weight=int(a),offset=offset,slots=m))
     offset+=m
   assert size*offset<=budget and offset<=16384
   for r in spec:
    buf.extend(struct.pack('<H',len(r)))
    for row in (r+[(0,0,0,0)]*6)[:6]:buf.extend(struct.pack('<BBhH',*row))
   count=sum(len(r)for r in spec)
   plans.append(dict(id=n,kind=k,budget=budget,used=size*offset,score=score,keys=count,rows=len(plan)))
   print(n,k,budget,offset*size,count,round(score))
 save8('learned8',records);save8('plan_index',plans)
 with (work8/'plans8.bin').open('wb')as h:h.write(buf);h.flush();os.fsync(h.fileno())
if __name__=='__main__':fit()
