from ledger import *
import math
# absolute mass S, two parity sums equal to zero, arbitrary signs
@lru_cache(None)
def ways(n,total):
 if total==0:return 1
 if n<1 or total<0:return 0
 return sum(2**k*math.comb(n,k)*math.comb(total-1,k-1) for k in range(1,min(n,total)+1))
def choose(n,k):
 return 0 if k<0 or n<k else math.comb(n,k)
@lru_cache(None)
def count(n,k,unit=False):
 # 2*k units of absolute mass
 h=n//2
 A=ways if not unit else lambda n,k:choose(n,k)*2**k
 return sum(A(h,2*i)*A(n-h,2*k-2*i)for i in range(k+1))
def tariff(n,t,unit,code):
 if t<1 or n<1:return 1e7
 if code==0:
  if t>8:return 1e7
  return 3+(count(n,t)-1).bit_length()
 if code==1:
  if t>8 or not unit:return 1e7
  return 3+(count(n,t,True)-1).bit_length()
 if code==2:
  if t>4 or not unit:return 1e7
  return 2+(count(n,t,True)-1).bit_length()
 return 1+(t.bit_length()-1)*2+(count(n,t)-1).bit_length()
def inspect(i):
 b=Panel(i);x,orig,l,w,d,p,I,ty,n=inp(i);u,e,j=coords(l);cum=np.r_[0,np.cumsum(orig!=0)];t=b.t[b.owner]
 cp=cum[e[t]+1]-cum[e[t]-l[t]+np.minimum(l[t],b.L)+1]
 same=b.same&b.local&(b.f<=3)
 live=b.same&(b.f<=3)&(b.H==b.M)&b.minus&(cp==b.M)&(l[t]//16==b.L//16)
 dr=(b.R[b.off][b.owner]-b.R)/32768.
 val=abs(orig);mass=np.r_[0,np.cumsum(val)]
 S=mass[e[t]+1]-mass[e[t]-l[t]+np.minimum(l[t],b.L)+1]
 assert not np.any(S[live]%2)
 out0=[]
 for k in range(4):
  cond=np.where(live)[0];cost=np.full(len(b.s),1e9)
  cost[cond]=[tariff(15-int(b.L[v]%16),int(S[v]//2),int(S[v])==int(b.H[v]),k)for v in cond]
  margin=np.where(live,dr-cost,-1e20)
  for scope in ('tu','cg'):
   # matched, same-terminal baseline; standalone alternatives and restoration compete.
   ref=(b.same&(b.f<=3)) if scope=='tu'else same
   base=b.J[b.choose(ref)]
   for nm,gate in [('all',b.L%16<15),('end4',(b.L%16>=12)&(b.L%16<15)),('sparse',(b.K<=4)&(b.L%16<15)),('large',(b.L>=16)&(b.L%16<15)),('root',(b.L<16)&(b.L%16<15))]:
    if k in [1,2]:gate=gate&(b.L%16<=13)
    active=gate&live
    freely=np.maximum.reduceat(np.where(active,margin,-1e20),b.off)
    normal=np.maximum.reduceat(np.where(ref|(~b.mask),b.J-gate,-1e20),b.off)
    exact=np.maximum(normal,freely-1)
    winners=(freely-1>normal)
    out0.append(dict(i=i,k=k,scope=scope,gate=nm,eligible=b.pc(gate[b.off]),freeMarker=b.pc(np.maximum(0,freely-base)),loss=b.pc(base-normal),recover=b.pc(exact-normal),net=b.pc(exact-base),used=b.w@winners))
 return out0
if __name__=='__main__':
 with ProcessPoolExecutor(3)as ex:r=list(ex.map(inspect,range(6)if 'all'in sys.argv else range(4)))
 write('suffix',sum(r,[]))
 for j in zip(*r):
  if j[0]['scope']=='cg' and j[0]['gate']in ('all','end4','large'):print(j[0]['k'],j[0]['gate'],np.round(np.mean([[q[k]for k in ['eligible','freeMarker','loss','net']]for q in j],0),6))
