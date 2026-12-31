from nominal import *
def case(i):
 b=batch(i);v,n,s,_=moment(b,8,True,True)
 owner=b['u'];mask=b['ep'];K=len(b['L']);gid=np.zeros(len(v),dtype=int)
 for ix,pos,c,a,e in stack(b):
  h,w=c.shape[1:];size=8 if min(h,w)>=8 else 4
  p=pos%(h*w)
  gid[ix]=owner[ix]*256+(p%w//size)*32+p//w
 ids,back=np.unique(gid,return_inverse=True);t=ids//256
 add=lambda x:np.bincount(back,x,minlength=len(ids))
 tu=lambda x:np.bincount(t,x,minlength=K)
 live=add(mask)>0;Y=b['y'];w=b['w']
 def nonempty(x):
  peak=np.full(K,-1.e15);np.maximum.at(peak,t[live],x[live])
  return np.where(peak>0,tu(x.clip(min=0)),peak)
 rows=[]
 for view in ['err','post']:
  e=b[view];F=4*w*Y*(Y+e);d=add(mask*F)
  neg=np.bincount(owner,~mask*np.maximum(0,-F));pos=np.bincount(owner,~mask*np.maximum(0,F))
  old=nonempty(-d)
  for name,s0 in [('R8',s),('P',v*(b['o']==0))]:
   a=add(w*s0*e);q=add(w*s0*s0)
   assert np.all(live[q>0])
   cap=np.divide(a*a,q,out=np.zeros_like(q),where=q>0)
   p=cap*(a>0);m=cap-p
   new=nonempty(m-p-d)
   low=tu(p)+np.maximum(tu(np.minimum(m-p,0)),np.maximum(0,new-pos)-np.maximum(0,old+neg))
   high=tu(p)+np.minimum(tu(np.maximum(m-p,0)),np.maximum(0,new+neg)-np.maximum(0,old-pos))
   assert np.all(high+1e-9>=low)
   assert np.all(low>=-1e-7)and np.all(high<=tu(cap)+1.e-8)
   if name=='R8':
    r=next(u for u in read(out/'flip.csv')if int(u['i'])==i and u['view']==view)
    assert high.sum()+1e-9>=float(r['upper'])and np.isclose(cap.sum(),float(r['supervise']))
   rows.append(dict(i=i,view=view,axis=name,active=(q>0).sum(),free=cap.sum(),positive=p.sum(),low=low.sum(),high=high.sum(),oneAddress=np.sum(np.maximum(cap-pct(i,1),0)),allAddress=cap.sum()-pct(i,(q>0).sum()),rowfee=pct(i,(q>0).sum()),quant=(2*a-q).sum()))
 return rows
def dual(i):
 x=np.load(data/f'tariff{i}.npz')['z']
 a=x[:,4:13].reshape(-1,3,3)/(.57*2.**((x[:,3]+.25)/3))[:,None,None]
 ix=np.arange(len(x));q=1+(a[:,1,1]<a[:,2,1]);ref=a[:,0]
 k=1+(a[:,1,2]<a[:,2,2]);p=lambda v:pct(i,np.sum(v))
 d=a[ix,q];f=a[ix,k,2]
 return dict(i=i,active=len(x),disagree=(q!=k).sum(),raw=p(d[:,0]-1),first=p((d[:,1]-1)*(x[:,0]==0)),other=p((d[:,1]-1)*(x[:,0]!=0)),post=p(d[:,2]-1),postMax=p(f-1),regret=p(f-d[:,2]),postDiff=p(f-ref[:,2]-1),unpaid=p(np.maximum(0,f)),unpaidAll=p(np.maximum(0,a.max(1)[:,2])),positive=p(np.maximum(0,d[:,1]-1)),free=p(np.maximum(0,d[:,1])))
if __name__=='__main__':
 with ProcessPoolExecutor(3)as ex:z=sum(ex.map(case,ids()),[])
 write('cap',z);rows=average(z,'cap_mean',['view','axis'],list(z[0])[3:])
 for r in rows:
  if r['split']in ['LB8','RA1','L26']:print(r['split'],r['view'],r['axis'],np.round([r[k]for k in ['free','positive','high','oneAddress','rowfee']],6))
 d=[dual(i)for i in ids()];write('regret',d);r=average(d,'regret_mean',[],list(d[0])[1:])
 print(r[-1])
