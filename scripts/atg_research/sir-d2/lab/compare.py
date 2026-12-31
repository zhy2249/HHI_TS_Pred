"""Private signed approximation with the same number of response bits as the shared code."""
from share import loadc
from base import *
import numpy as np
peers=['kH25_28','kH25_17','kH13_17','kH40_28']
def money(name):
 z=name[1:];src='u'+z
 _,K=map(int,(models/(src+'.atlas')).read_text().splitlines()[0].split());a=int(z[-2])
 terms=loadc('t'+z.split('_')[0]);plan=(models/(src+'.atlas')).read_text().splitlines()[K+1:]
 exact=(models/(src+'.indexed')).read_text().splitlines()
 budget=K*(1<<a)*5;channels=[];opt=[];avoided=0
 for n,((g,j,mask,c,w,h),line)in enumerate(zip(terms,plan)):
  gg,jj,m,off,sc,ff,*repl=map(int,line.split());assert (gg,jj,m)==(g,j,mask)
  if ff==-1 or not mask:continue
  budget+=(len(repl)-m.bit_count())*lg(K)
  avoided+=a
  channels.append(n);idx=[]
  # Per-slot signed scalar offsets, shifts and bits. Information is teacher curvature, from the training set.
  for bits in [2,3,4,5,6]:
   qmax=(1<<(bits-1))-1;rr=np.repeat(2**np.arange(6),4)
   bb=np.tile([round(c),round((w.max()+w.min())/2),0,round(w.mean())],6).astype(int)
   best=math.inf
   for ran in range(7):
    codes=np.clip(np.rint((w-bb[:,None])/rr[:,None]),-qmax-1,qmax).astype(int)
    cost=((w-bb[:,None]-rr[:,None]*codes)**2)@h
    k=int(cost.argmin())
    if cost[k]<best:
     best=cost[k];sel=(len(w)*bits,best,(g,j,mask,int(bb[k]),int(rr[k]),-bits,*codes[k].tolist()))
    bb=np.rint(c-rr*(codes@h)/h.sum()).astype(int)
   idx.append(sel)
  opt.append(idx)
 def run(nm,B):
  dp=np.full(B+1,np.inf);dp[0]=0;track=[]
  for opts in opt:
   row=np.zeros((5,B+1))+np.inf
   for i,(n,cost,_)in enumerate(opts):row[i,n:]=dp[:-n]+cost
   track.append(row.argmin(axis=0).astype('u1'));dp=row.min(axis=0)
  A=int(dp.argmin());assert np.isfinite(dp[A]);price=A
  a0=plan.copy();vals=exact.copy()
  bits_used=co.Counter()
  for n,k in reversed(list(enumerate(channels))):
   chosen=int(track[n][A]);sz,loss,out=opt[n][chosen];A-=sz
   g,j,m,b,k0,ff,*q=out;a0[k]=' '.join(map(str,out))
   bits_used[-ff]+=1
   vals[k]=' '.join(map(str,[g,j,m,0,*[k0*x+b for x in q]]))
  assert A==0
  write(models/(nm+'.atlas'),'0 0\n'+'\n'.join(a0)+'\n')
  write(models/(nm+'.indexed'),'\n'.join(vals)+'\n')
  print(nm,B,price,dict(bits_used))
 # First match response bytes, then also approximate the room for per-query inversions.
 run(name,budget);run('kA'+z[1:],budget+avoided)
if __name__=='__main__':
 for k in peers:money(k)

