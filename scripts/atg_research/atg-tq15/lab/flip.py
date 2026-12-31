from nominal import *
def case(i):
 b=batch(i);v,n,s,stat0=moment(b,8,True,True)
 # Build row-inversion orbits. An orbit identity is fixed by the bypass pattern and block geometry.
 owner=b['u'];mask=b['ep'];K=len(b['L'])
 gid=np.zeros(len(v),dtype=int)
 for ix,pos,c,a,e in stack(b):
  h,w=c.shape[1:];size=8 if min(h,w)>=8 else 4
  p=pos%(h*w)
  gid[ix]=owner[ix]*256+(p%w//size)*32+p//w
 ids,back=np.unique(gid,return_inverse=True);t=ids//256
 add=lambda x:np.bincount(back,x,minlength=len(ids))
 tu=lambda x:np.bincount(t,x,minlength=K)
 nlead=add(mask)>0;signal=add(abs(s))>0
 assert np.all(nlead[signal])
 assert not np.any(mask&(b['n']==0)) and np.all(s[b['o']!=0]==0)
 nPred=np.bincount(owner,((b['o']!=0)&~mask).astype(int));assert max(nPred)<=4
 z=[]
 for mode in ['raw','err','post']:
  e=b[mode];w=b['w'];Y=b['y']
  F=4*w*Y*(Y+e);gain0=tu(add(w*s*(2*e-s)))
  d=add(mask*F);inc=-4*add(w*s*e)
  # Upper and lower sandwich when the set of signs predicted by conventional syntax may change its values.
  # Only rows with a physical donor are included. Old/new codebooks share that exact set of rows.
  neg=np.bincount(owner,~mask*np.maximum(0,-F));pos=np.bincount(owner,~mask*np.maximum(0,F))
  old=tu(np.maximum(0,-d));new=tu(np.maximum(0,inc-d))
  up=np.minimum(tu(np.maximum(0,inc)),np.maximum(0,new+neg)-np.maximum(0,old-pos))
  lo=np.maximum(tu(np.minimum(0,inc)),np.maximum(0,new-pos)-np.maximum(0,old+neg))
  # tighten: never add the predicted-sign allowance if all nonempty row subsets are too expensive
  def nonempty(x):
   peak=np.full(K,-1.e15);np.maximum.at(peak,t[nlead],x[nlead])
   return np.where(peak>0,tu(np.maximum(0,x)),peak)
  safeold=nonempty(-d);safenew=nonempty(inc-d)
  up=np.minimum(up,np.maximum(0,safenew+neg)-np.maximum(0,safeold-pos))
  lo=np.maximum(lo,np.maximum(0,safenew-pos)-np.maximum(0,safeold+neg))
  same=new-old;active=(tu(signal)>0)
  assert np.all(up>=same-1e-8)and np.all(lo<=same+1e-8)
  # a second independence check: power of the zero correction is its same-row even penalty
  energy=tu(add(w*s*s));free=tu(np.maximum(0,inc))
  perfect=np.zeros(len(ids));B0=add(w*s*e);E0=add(w*s*s)
  np.divide(B0**2,E0,out=perfect,where=E0>0)
  assert np.all(tu(perfect)>=gain0+free-1e-7)
  z.append(dict(i=i,view=mode,live=int(sum(signal)),flippable=int(sum(nlead)),blocks=int(sum(active)),locked=int(sum(active&(abs(up-lo)<1e-9))),sp0=int(sum(active&(nPred==0))),held=gain0.sum(),free=(gain0+free).sum(),reverseBest=(gain0+same).sum(),low=(gain0+lo).sum(),upper=(gain0+up).sum(),power=energy.sum(),supervise=tu(perfect).sum(),swapExtra=same.sum(),rawLoss=int(np.sum(nlead&(d<0))),tightExtra=up.sum()))
 return z
if __name__=='__main__':
 with ProcessPoolExecutor(3)as ex:z=sum(ex.map(case,ids()),[])
 write('flip',z)
 s=average(z,'flip_mean',['view'],['held','free','reverseBest','low','upper','power','supervise','swapExtra','tightExtra'])
 for t in s:
  if t['split']in ['L26','LB8','RA1']:print(t['split'],t['view'],np.round([t[k]for k in ['held','free','reverseBest','low','upper','supervise','tightExtra']],7))
