from run import *
from concurrent.futures import ProcessPoolExecutor
E=[''.join(map(str,r))for r in it.permutations(range(4))]
def one(i):
 b=Batch(i);res=[]
 for price in ('conditional','r'):
  c=b.solve(style=1,rate=price)
  for e in E:
   out=b.solve(C+e,style=1,rate=price)
   res.append(dict(i=i,rate=price,mode='even',g=e,delta=b.gain(c,out)))
  for e in E:
   if e[0]!='0' or not all(e[int(e[j])]==str(j)for j in range(4)):continue
   out=b.solve(e+C[4:]+C[:4],style=1,rate=price)
   res.append(dict(i=i,rate=price,mode='zero',g=e,delta=b.gain(c,out)))
  for a in range(-128,257,64):
   for z in range(-256,129,64):
    out=b.solve(par=(a,z),style=1,rate=price)
    res.append(dict(i=i,rate=price,mode='unit',g=str((a,z)),delta=b.gain(c,out)))
 return res
if __name__=='__main__':
 with ProcessPoolExecutor(5)as f:t=sum(f.map(one,ids('learn')),[])
 write('expand',t)
 for tag in ['even','zero','unit']:
  ans=[]
  for g in dict.fromkeys(q['g']for q in t if q['mode']==tag):
   ans.append([np.mean([q['delta']for q in t if q['mode']==tag and q['g']==g and q['rate']==p])for p in ['conditional','r']]+[g])
  print(tag,[(e,round(a,5),round(b,5))for a,b,e in sorted(ans,reverse=True)[:8]],flush=True)
