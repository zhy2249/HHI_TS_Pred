from chain import *
def function(b,m,s,table,signed):
 u,k,key,valid=keys4(b,m,s)
 base=center(np.where(m,2*m-s%2,0),b.d[u])
 d=np.where(valid,table[key],0)
 shrink=np.clip(base+np.sign(d)*np.floor(abs(d)*b.d[u]/64+.5),np.where(m,1,-32767),32767)
 sigma=np.sign(signed)
 return np.where(m!=0,sigma,np.where(valid,sigma[k],0))*shrink
def one(i):
 banks=np.load(data/'banks.npz')
 b=Batch(i);old=get(b,'old');orig=old[2]*np.sign(b.o)
 P0=np.load(data/f'errors{i}.npz')['v'].astype(float)
 modes=[b.x,orig+P0[:,0],orig+P0[:,1]]
 q=[]
 for tag,width in it.product(['R','J','N'],[4,16]):
  table=banks[tag]
  u0=function(b,old[0],old[1],table,b.o);fixed=u0-orig
  for scope in ['actual','solver']:
   ref=old if scope=='actual'else get(b,'best')
   base=wide(b,ref,empty,width);R,Y,_=apply(b,base[1],base[2],empty)
   y,m,s=wide(b,ref,table,width);T,W,_=apply(b,m,s,table)
   d=W-Y;adj=Y-orig
   terms=[pct(i,(R-T).sum()+np.sum(b.w[b.u]*(x-Y+ x-W)*d))for x in modes]
   checks=[pct(i,np.sum(b.w[b.u]*(x-orig+x-u0)*fixed))for x in modes]
   assert abs(terms[0]-pct(i,(base[0][:,0]-y[:,0]).sum()))<1e-7
   nz=(b.o!=0);c=~nz
   q.append(dict(i=i,tag=tag,width=width,path=scope,proxy=terms[0],before=terms[1],final=terms[2],baseShift=pct(i,(np.add.reduceat(old[-1],b.e-b.l)-R).sum()+np.sum(b.w[b.u]*(2*P0[:,0]-adj)*adj)),rate=pct(i,(R-T).sum()),oldX=checks[0],oldPre=checks[1],oldFinal=checks[2],zeroPre=pct(i,np.sum(b.w[b.u][c]*(2*P0[c,0]-fixed[c])*fixed[c])),zeros=int(np.sum(c&(fixed!=0))),support=int(np.sum((base[1]==0)!=(m==0)))))
 return q
if __name__=='__main__':
 with ProcessPoolExecutor(3)as ex:r=sum(ex.map(one,ids()),[])
 write('project',r);g=average(r,'project_mean',['tag','path','width'],['proxy','before','final','baseShift','rate','oldX','oldPre','oldFinal','zeroPre','support'])
 for v in g:
  if v['split']in ['L26','LB8']and v['tag']in ('J','N','R'):
   print(v['split'],v['tag'],v['path'],v['width'],np.round([v[c]for c in ['proxy','before','final','oldPre','oldFinal','zeroPre']],6))
