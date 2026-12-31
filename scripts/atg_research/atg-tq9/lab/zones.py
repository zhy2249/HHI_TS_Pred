from run import *
def assess(i):
 b=Batch(i);x=b.x;u=b.u;pos=np.arange(len(x));j=pos-b.e[u]+b.l[u];k=b.e[u]-pos
 group={'L0': (j==0)&(k==0),'L1-3':(j>0)&(j<4)&(k==0),'L4-15':(j>=4)&(j<16)&(k==0),'L16+':(j>=16)&(k==0),'within3':(j>0)&(k>0)&(k<=3),'DC':(j==0)&(k>0),'ac':(j>0)&(k>3)}
 group.update({'act'+str(t): (b.k//2%5==t)&(k>0)for t in range(5)})
 group.update({'density'+str(t):(k>0)&(np.searchsorted([.05,.15,.4,.8],(b.l+1)/b.n)[u]==t)for t in range(5)})
 z=[]
 for a in (1,3):
  out,m,s,y=b.solve(style=a,trace=True)
  n=np.where(m>0,2*m-s%2,0).clip(0,6);diff=(abs(x)-y)/b.d[u];wt=b.w[u]*b.d[u]**2*100/b.B
  for key,keep in group.items():
   r=np.bincount(n,wt*keep,minlength=7);d=np.bincount(n,wt*diff*keep,minlength=7)
   z.append(dict(i=i,style=a,zone=key,**{'x'+str(t):d[t]for t in range(1,7)},**{'v'+str(t):r[t]for t in range(1,7)}))
 return z
if __name__=='__main__':
 v=sum([assess(i)for i in ids('learn')],[]);write('zones',v)
 for key in dict.fromkeys(t['zone']for t in v):
  print(key,end=' ')
  for st in (1,3):
   y=[t for t in v if t['zone']==key and t['style']==st]
   s=lambda x:np.array([sum(float(u[x+str(i)])for u in y)for i in range(1,7)])/12
   w=s('v');n=s('x');print(np.round(n[:3]/(w[:3]+1e-9),3),w[:2].round(2),np.sum(n*n/(w+1e-9)).round(4),end=' ')
  print()
