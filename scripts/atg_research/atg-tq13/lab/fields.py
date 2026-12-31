from wide import *
def readouts(b):
 # safe, visible for every candidate 
 v=b.u-b.K
 return dict(E=v,M=b.u,O=b.v%4,K=b.K,L=b.L,A=b.wh//16,H=b.v-b.u,F=b.u*4//b.K,D=b.K*8//(b.L+1),Z=b.L+1-b.K)
def groups1(i):
 b=WBank(i);r=[]
 for tag,t in readouts(b).items():
  for f in (1,2,3,4):
   for fee in [0,1]:
    for y in [0,1,2,3,4,6,8,12,16,24,32,48,64,96,128]:
     for sign in [0,1]:
      gate=(t>y)^sign;u=(b.F==0)&((gate==0)|(fee==1)) | ((b.F==f)&(gate!=0))
      v=b.max(np.where(u,b.g-gate*fee,-1e3));cost=v.sum()
      r.append(dict(i=i,t=tag,f=f,fee=fee,y=y,s=sign,value=pct(i,cost),failed=sum(v<-500)))
 return r
if __name__=='__main__':
 with ProcessPoolExecutor(4)as ex:a=list(ex.map(groups1,range(4)))
 write('gates',sum(a,[]))
 for tag in readouts(WBank(0)):
  for fee in [0,1]:
   g=[x for x in zip(*a)if x[0]['t']==tag and x[0]['fee']==fee and not any(u['failed']for u in x)]
   if g:
    x=max(g,key=lambda v:sum(r['value']for r in v))
    print(tag,fee,x[0]['f'],x[0]['y'],x[0]['s'],np.mean([u['value']for u in x]).round(4),np.round([u['value']for u in x],3))
