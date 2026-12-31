from design import *
lib.exitcost.argtypes=[ci,pp,pp,pp,ci,ci,cd,ci,pp,pp];lib.exitcost.restype=None
def exits(h,p,planes=P0,field=0,kind=0,rho=1.):
 n=len(h);x=np.empty((n,len(planes)+1,4))
 assert h.shape==(n,10)and p.shape==(n,16,7)and h.flags.c_contiguous and p.flags.c_contiguous and planes.dtype=='i4'and planes.flags.c_contiguous
 lib.exitcost(n,*ptr(h,p,rate),field,kind,rho,len(planes),planes.ctypes.data,x.ctypes.data)
 return x
def index(h,cls):
 return (h[:,4].astype(int)+2*(h[:,2]>=3)+4*(h[:,2]>=15)) if cls else h[:,4].astype(int)
def estimate(i):
 h,p,o=sheet(i);t=np.zeros((8,4,len(P0),5))
 for j in range(0,len(h),100):
  batch=slice(j,j+100);z=exits(h[batch],p[batch])
  v0=z[:,:1,:];win=v0.min(2);other=np.stack([np.delete(v0,l,2).min(2)for l in range(4)],2)
  ch=index(h[batch],1)
  for lab in range(4):
   gap=v0[:,:,lab]-win;c=z[:,1:,lab]-win;active=gap<=1e-8
   # Old winner stays represented by any other exit; charge its best alternative when this one moves.
   g=-np.minimum(c,other[:,:,lab]-win)
   f=(gap.clip(0,1)-c.clip(0,1))*(~active)
   add=(1.*(c<=1)-1.*(gap<=1))*(~active)
   allg=np.stack([g,f,add,np.minimum(g,0),np.maximum(g,0)],2)
   for cls in np.unique(ch):t[cls,lab]+=allg[ch==cls].sum(0)
 np.save(cache/f'exit{i}.npy',t*100/int(points()[i-6]['whole_bits']))
def decide():
 x=np.stack([np.load(cache/f'exit{i}.npy')for i in ids('learn')]);q=x.mean(0)
 y=np.mean([np.load(cache/f'exit{i}.npy')for i in ids('select')],0)
 ps=[];matrix=[]
 for region in ['inner','full','broad']:
  label=1 if region=='broad'else 0
  pl=np.arange(len(P0));elig=P0[:,1]<4 if region=='inner'else pl>=0
  for typ in ['F','G','J','strict','safe','half']:
   name=region+'_'+typ;r=[];gl=np.zeros(5);gh=np.zeros(5)
   for gr in ([0,1,2,3,6,7] if label else [0,1]):
    sel=np.arange(8)==gr if label else np.arange(8)%2==gr
    tab=q[sel].sum(0);g,f,cut,loss,pos=tab.transpose(2,0,1)
    scores={'F':f,'G':g,'J':g+f,'strict':np.where(g>=0,f,-np.inf),'safe':np.where(loss>=-.001,f,-np.inf),'half':np.where((g>=0)&(loss>=-.001),g+.5*f,-np.inf)}[typ]
    scores[:,~elig]=-np.inf
    l,k=np.unravel_index(np.argmax(scores),scores.shape)
    if scores[l,k]<1.e-9:continue
    a,b,t=map(int,P0[k]);vv=y[sel].sum(0)[l,k];gl+=tab[l,k];gh+=vv
    r.append([int(gr),int(l),a,b,t])
    ps.append(dict(name=name,group=gr,exit=l,low=a,high=b,tick=t,gain=tab[l,k,0],F=tab[l,k,1],rawLoss=tab[l,k,3],select=vv[0],sF=vv[1]))
   matrix.append(dict(name=name,grid=label,rows=r))
   print(name,len(r),np.round([*gl[:2],*gh[:2]],6))
 save('exitfit',ps);(out/'exits.json').write_text(json.dumps(matrix,indent=1))
if __name__=='__main__':
 with ProcessPoolExecutor(5)as ex:list(ex.map(estimate,ids('learn','select')))
 decide()
