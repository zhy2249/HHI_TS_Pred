from chain import *
def one(i,tag,t,low):
 b=Batch(i);old=get(b,'best');m,s,y,r=old;tab=np.load(data/'banks.npz')[tag];k,M,S=wide(b,old,tab,4);idx=np.arange(b.e[t]-b.l[t]+low+3,b.e[t]-b.l[t]+low-1,-1)
 result=[]
 for name,q,w,h in [('Current',m,s,empty),('change',m,s,tab),('joint',M,S,tab)]:
  R,Y,V=apply(b,q,w,h)
  rt=fees(b,w,q)
  for pos in idx:
   result.append(dict(i=i,tag=tag,tu=t,method=name,j=int(b.j[pos]),src=b.x[pos],d=b.d[t],weight=b.w[t],m=q[pos],s=w[pos],y=Y[pos],D=b.w[t]*(b.x[pos]-Y[pos])**2,R=rt[pos],C=b.w[t]*(b.x[pos]-Y[pos])**2+rt[pos]))
 return result
if __name__=='__main__':
 r=sum([one(*a)for a in [(0,'R',2687,12),(0,'R',44,16),(2,'R',61,4),(0,'J',1031,20)]],[])
 write('illustration',r)
 for k in range(0,len(r),4):
  v=r[k:k+4];print(v[0]['tu'],v[0]['method'],[t['m']for t in v],[round(sum(t[f]for t in v),5)for f in ['D','R','C']])
