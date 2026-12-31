from run import *
from concurrent.futures import ProcessPoolExecutor
# 12 topology orbits, same branch budget
GG=[C if t['g']=='01323201'else t['g'] for t in graphs()if t['full']]
def run(i):
 b=Batch(i);r=[];diag=[]
 for rate in ['r','flat']:
  base=b.solve(style=1,rate=rate)
  for g in GG:
   out,m,s,z=b.solve(g,style=1,trace=True,rate=rate)
   diff=(abs(b.x)-z)/b.d[b.u];wt=b.w[b.u]*b.d[b.u]**2
   k=np.where(m>0,2*m-s%2,0).clip(0,7)
   x=np.bincount(k,wt*diff,minlength=8);a=np.bincount(k,wt,minlength=8)
   delta=x/np.maximum(a,1e-9);q=100./b.B
   p=dict(i=i,g=g,price=rate,change=b.gain(base,out),slope=q*np.sum((x[1:3]**2)/np.maximum(1e-9,a[1:3])),d1=delta[1],d2=delta[2],d3=delta[3],d4=delta[4],w1=q*a[1],w2=q*a[2],w3=q*a[3],w4=q*a[4])
   r.append(p)
   if g==C:
    for style in (1,3):
     v,m,s,z=b.solve(style=style,rate=rate,trace=True)
     for group in ('last','ac','dc'):
      keep={'last':np.arange(len(m))==b.e[b.u],'ac':(np.arange(len(m))!=b.e[b.u])&(np.arange(len(m))!=b.e[b.u]-b.l[b.u]),'dc':(b.l[b.u]>0)&(np.arange(len(m))==b.e[b.u]-b.l[b.u])}[group]
      k=np.where(m>0,2*m-s%2,0).clip(0,7);dif=(abs(b.x)-z)/b.d[b.u]
      cnt=np.bincount(k,wt*keep,minlength=8);num=np.bincount(k,wt*dif*keep,minlength=8)
      diag.append(dict(i=i,price=rate,group=group,style=style,**{'n'+str(j):num[j]*q for j in range(1,7)},**{'w'+str(j):cnt[j]*q for j in range(1,7)}))
 return r,diag
if __name__=='__main__':
 with ProcessPoolExecutor(5)as f:parts=list(f.map(run,ids('learn')))
 t=sum([r for r,d in parts],[]);write('orbits',t);write('cells',sum([d for r,d in parts],[]))
 for g in GG:
  print(g,end=' ')
  for price in ['r','flat']:
   rr=[q for q in t if q['g']==g and q['price']==price]
   print(np.round([np.mean([r[k] for r in rr])for k in ['change','slope','d1','d2','d3','d4']],4),end=' ')
  print()
