from shape import *
def readone(i):
 z=np.load(cache/f'pilot{i}.npz')
 return z['h'],z['v'].astype('f8')
def clusters(h,g):
 p,w,d,cu,L,QP,I,bt,T,Z,K,B,t,r=h.T;N=w*d
 if g==0:return np.zeros(len(p),int)
 if g==1:return I
 if g==2:return 7*I+np.searchsorted([1,4,8,16,32,64],K)
 if g==3:return 6*I+np.searchsorted([16,32,64,128,256],N)
 if g==4:return (np.searchsorted([32,64,128,256],N)*5+np.searchsorted([1,4,8,16],K))*2+I
 if g==5:return (np.searchsorted([32,64,128,256],N)*5+np.searchsorted([1,4,8,16],K))*2+(cu>=36)
def split2(x,wt):
 v=np.argsort(x,kind='stable');a=x[v];w=wt[v]
 t=np.cumsum(w);s=np.cumsum(w*a)
 b=s[-1]/t[-1];mean=b*b*t[-1];Q=t[:-1];S=s[:-1]
 if len(x)<2:return b,b,b,mean,0.
 left=S/Q;right=(s[-1]-S)/(t[-1]-Q)
 between=Q*(t[-1]-Q)/t[-1]*(left-right)**2
 k=between.argmax()
 return b,left[k],right[k],mean,between[k]
def train(g,who=2):
 z=[readone(i)for i in ids('learn')];h,v=map(np.concatenate,zip(*z));w=np.concatenate([np.full(len(a),100/bits(i)/len(z))for (a,b),i in zip(z,ids('learn'))]);c=clusters(h,g);out1=[]
 for k in np.unique(c):
  mask=c==k;u=v[mask];wa=w[mask]
  for j,name in enumerate(axes):
   ok=u[:,j,0]>0
   if ok.sum()<32:continue
   m,l,r,b,gain=split2(u[ok,j,who],wa[ok]);unit=wa[ok].sum()
   a=u[ok,j,who]
   out1.append(dict(g=g,k=k,obs=who,name=name,mean=m,left=l,right=r,old=b,new=gain,inc=gain-unit,paid=b+gain-unit,fee=unit,eff=gain/unit,live=ok.sum(),all=np.sum(a*a*wa[ok])/unit))
 return out1
if __name__=='__main__':
 r=[]
 for mode in [1,2,3]:
  for g in range(6):
   rows=train(g,mode);r.extend(rows)
   total=0
   for k in set(z['k']for z in rows):
    s=[t for t in rows if t['k']==k];total+=max([0.]+[u['inc']for u in s])
   best=sorted(rows,key=lambda x:-x['inc'])[:2]
   print(mode,g,'%.6f'%total,[(q['name'],int(q['k']),round(float(q['inc']),5),round(float(q['eff']),4))for q in best])
 write('screen',r)
