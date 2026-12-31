from gram import *
from screening import readone
def value(i,gm):
 h,g,d=getm(i);w=100/bits(i)
 c=cluster(h,8)
 y=[]
 for cell,(mu,plus,minus)in gm.items():
  keep=c==cell
  a=g[keep];b=d[keep]
  X,M,P=[np.stack([score(a,b[:,:,s],u)for s in range(3)],1)for u in [mu,plus,minus]]
  j=(M[:,1]>P[:,1])
  z=np.where(j[:,None],M,P);base=X.sum(0)*w
  J=z.sum(0)*w
  y.append(dict(i=i,cell=cell,n=len(z),hits=j.sum(),fee=w*len(z),fixed=base[1],gross=J[1],net=J[1]-w*len(z),difference=J[1]-base[1]-w*len(z),post=J[2]-w*len(z),postinc=J[2]-base[2]-w*len(z),biased=max(M[:,1].sum(),P[:,1].sum())*w))
 return y
def G():
 col=list(range(14));train=mix(ids('learn'),col)
 s,m=splitall(col,8,train,1)
 gm={int(v['cell']):m[int(v['cell'])] for v in s if v['inc']>0};print('G',list(gm))
 np.savez_compressed(data/'g8.npz',**{f'g{k}':np.stack(v)for k,v in gm.items()})
 rows=sum([value(i,gm)for i in ids()],[])
 write('g8',rows)
 z=[]
 for i in ids():
  y=[t for t in rows if t['i']==i];z.append({k:(i if k=='i' else sum(t[k]for t in y))for k in y[0] if k!='cell'})
 write('paid',z);res=average(z,'paid_mean',[],list(z[0])[1:])
 for t in res:print(t['split'],np.round([t[x]for x in ['fee','fixed','gross','net','difference','post','postinc']],6))
def simple():
 high=[r for r in read(out/'screen.csv')if r['name']=='smooth'and int(r['g'])==3 and int(r['k'])==5 and r['obs']=='2'][0]
 # Scale is in normalized projection distances, no assumption of attainable integer scale.
 print('scale',[high[k] for k in ['mean','left','right']])
 m,a,b=[float(high[k])for k in ['mean','left','right']]
 rows=[]
 for i in ids():
  h,z=readone(i);v=z[:,11,:];mask=(clusters(h,3)==5)&(v[:,0]>0)
  x=v[mask,2].astype(float);t=v[mask,3].astype(float)
  n=len(x);new=np.where(x<=(a+b)/2,a,b)
  pc=lambda q:pct(i,np.sum(q))
  fixed=pc(2*x*m-m*m);old=pc(2*t*m-m*m)
  r=pc(2*x*new-new**2-1);s=pc(2*t*new-new**2-1)
  rows.append(dict(i=i,n=n,fee=pct(i,n),first=int(sum(h[mask,0]==0)),fixed=fixed,net=r,inc=r-fixed,post=s,postinc=s-old))
 write('smooth',rows);res=average(rows,'smooth_mean',[],list(rows[0])[1:])
 for t in res:print(t['split'],np.round([t[x]for x in ['fee','fixed','net','inc','post','postinc']],6))
if __name__=='__main__':G();simple()
