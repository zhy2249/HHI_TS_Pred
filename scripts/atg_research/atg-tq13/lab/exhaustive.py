"""Independent enumeration via maxima on subarrays for all 5^8 shared assignments."""
from wide import WBank
from dataset import *
def truth(i):
 b=WBank(i)
 # Compute each row under a rule directly: old entry unconditional if the chosen symbol is disabled,
 # old entry pays a bit if the tag opens a choice, other branches pay one if the label agrees.
 v=np.full((b.n,8,5),-1.e6)
 h=b.s+4*((b.v-b.u)%4!=0)
 for k in range(5):
  enabled=(b.L>=32)&(k>0)
  ok=(b.F<=0)|(enabled&(b.F==k))
  np.maximum.at(v[:,:,k],(b.id[ok],h[ok]),(b.g[ok]-enabled[ok])*25/bits(i))
 return v
def brute():
 u=np.concatenate([truth(i)for i in range(4)])
 # Label axes are independent dimensions in a direct tensor. Ignore a coordinate only if its best
 # value cannot beat a guaranteed available value.
 from collections import defaultdict
 terms=defaultdict(list);constant=0
 for m in u:
  base=m.min(1).max()
  active=tuple(np.flatnonzero(m.max(1)>base))
  if not active:constant+=base
  else:terms[active].append((base,m))
 scores=np.zeros([5]*8);scores+=constant
 summary=[]
 for g,a in terms.items():
  z=np.zeros([5]*len(g))
  j=np.indices(z.shape)
  for floor,m in a:
   v=floor
   for r,slot in enumerate(g):v=np.maximum(v,m[slot,j[r]])
   z+=v
  scores+=z.reshape([5 if k in g else 1 for k in range(8)])
 order=np.argsort(-scores.ravel());ans=[]
 for t in order[:8]:
  h=np.unravel_index(t,scores.shape);a=np.array(h);exact=u[:,np.arange(8),a].max(1).sum()
  assert abs(scores[h]-exact)<1e-9
  ans.append(dict(rank=len(ans)+1,rule=''.join(str(n)for n in h),gain=exact,count=scores.size,groups=len(terms)))
 assert ans[0]['rule']=='13001313'
 write('exhaustive',ans)
 print(ans[:2])
if __name__=='__main__':brute()
