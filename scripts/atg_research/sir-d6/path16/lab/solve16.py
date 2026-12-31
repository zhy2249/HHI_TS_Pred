from stats16 import *
def solve():
 cases=[(name,r,a,l)for name in ['base','residual']for r,a,l in [(.1,16,1),(.1,64,1),(.25,256,1),(.35,1024,1),(1.,256,1),(.1,256,.5)]]
 results=[D[:,7:].copy()for v in cases];rows=[]
 for g,k in enumerate(width):
  if k==0:continue
  n,cnt,vis,h,d,b,H=get('train',g)
  _,_,_,h1,d1,b1,Q=get('select',g)
  start=index[g];z=D[start:start+k,7:].ravel()
  I=np.arange(len(z));weight=H[I,I];q=Q[I,I]
  for i,(name,r,a,fac)in enumerate(cases):
   v=d if name=='residual'else b
   B=H.copy();B[I,I]+=r*weight+a
   step=np.linalg.solve(B,v)*fac
   x=np.clip(z+np.rint(step),-127,127).astype('i')
   results[i][start:start+k]=x.reshape(k,64)
   y=x-z;cost=.5*y@Q@y
   rows.append(dict(g=g,id=i,target=name,r=r,a=a,step=fac,delta=np.abs(y).mean(),maximum=np.max(abs(y)),linear=float(y@d1),cost=cost,valid=float(y@d1)-cost,raw=float(y@b1)-cost))
 for i,x in enumerate(results):writearr(f't{i}',x.astype('i1').tobytes())
 save16('solved',rows)
 den=sum(int(z['bits'])for z in co.values()if z['part']=='select');f=unit**2*100./math.log(2)/den
 for k,r in by(rows,lambda x:x['id']).items():print(k,cases[k],*[round(sum(x[key]for x in r)*f,5)for key in ['linear','cost','valid','raw']])
if __name__=='__main__':solve()
