from near import *
def exact(i):
 b=WBank(i)
 none=b.F<0
 end=np.r_[b.F[1:]!=b.F[:-1],True]
 pairs=np.stack([np.flatnonzero(end&(b.F==j))for j in range(9)],axis=1)
 s=b.j0
 for y in [b.s,b.K,b.L,b.u,b.v,b.dc]:assert (y[pairs]==y[s,None]).all()
 assert np.allclose(b.D[pairs[:,0]],b.D[s])and np.allclose(b.R[pairs[:,0]],b.R[s])
 return b,pairs
def main(i):
 b,z=exact(i);a=z[:,0];x=b.D[a,None]-b.D[z];p=b.R[z]-b.R[a,None]
 stats=[]
 masks={'all':b.L[a]>=0,'big':b.K[a]>15,'small':b.K[a]<=4,'dc':b.L[a]==0,'low':b.u[a]<=4,'intra':b.I[a]==1,'head':b.fr[a]==0,'later':b.fr[a]>0}
 for k,mask in masks.items():
  for j in range(1,9):
   u=x[mask,j];v=p[mask,j]
   stats.append(dict(i=i,scope=k,layer=j,tu=len(u),charge=b.pc(mask),profit=b.pc(u),free=b.pc(u.clip(0)),charged=b.pc(u.clip(0)-1),visible=b.pc((u-1).clip(0)),sameRate=np.mean(abs(v)<1e-9)if len(v)else 0,firm=b.pc((u-v).clip(0)),p1=b.pc((u>1)),med=np.median(u)if len(u)else 0,max=u.max(initial=0)))
 return stats
if __name__=='__main__':
 a=list(map(main,range(4)));write('grade',sum(a,[]))
 for h in zip(*a):
  if h[0]['scope']=='all':
   print(h[0]['layer'],np.round([[v[k]for k in ['profit','free','charged','visible','sameRate','p1']]for v in h],3))
