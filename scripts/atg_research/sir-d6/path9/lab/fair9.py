from palette9 import *
def encode_idx(tag,k):
 b=(work9/(tag+'.pal')).read_bytes()
 n=int(math.log2(k));c=np.frombuffer(b,np.uint8)
 keys=np.unpackbits(c[k*2:],bitorder='little').reshape(N,n)
 idx=(keys*(1<<np.arange(n))).sum(1)
 sel=c[:k].astype(np.int32)*255+127+c[k:2*k].view(np.int8)
 assert np.all((sel>=0)&(sel<len(ag)))
 return sel,idx
def match(x,k,starts,rounds=16):
 trials=[]
 for j,init in enumerate(starts):
  p=init.copy();last=-1
  for _ in range(rounds+1):
   R=np.empty(N,int);err=np.empty(N)
   for lo in range(0,N,1600):
    a=slice(lo,lo+1600);z=x[a]@arr[p].T
    R[a]=z.argmin(1);err[a]=z.min(1)
   trials.append((err.sum(),j,p.copy(),R.copy()))
   if last==err.sum():break
   last=err.sum()
   stats=np.stack([np.bincount(R,weights=u,minlength=k)for u in x.T],axis=1)
   p=(stats@arr.T).argmin(1)
   dead=np.flatnonzero(stats[:,0]==0)
   if len(dead):
    for r,i in zip(dead,np.argsort(-err)[:len(dead)]):p[r]=int(np.argmin(x[i]@arr.T))
 return min(trials,key=lambda p:p[0])
def fair():
 h=obs('train');w=obs('select');a,b=param9()
 figs=[];blobs=[]
 for k in [16,64]:
  starts=[encode_idx('p'+str(i)+'_'+str(k),k)[0]for i in (-1,1,3)]
  for t in [-1,1,3]:
   for delta in ([0,.25,1.] if t==3 else[0]):
    H=h[t].copy()
    if t==-1:H[:]=0;H[:,0]=H[:,2]=1
    x=loss(H,prior=.001 if not delta else .025,gain=delta)
    e,j,c,f=match(x,k,starts)
    tag='a%d_%s_%d'%(k,str(t),int(4*delta))
    write(tag,ag[c],ug[c],f)
    # Limit to the training criterion for choosing the initialization.
    figs.append(dict(tag=tag,n=k,horizon=t,gain=delta,start=j,objective=e,train=costmap(a,b,ag[c][f],ug[c][f],[h[3]]),held=costmap(a,b,ag[c][f],ug[c][f],[w[3]])))
    blobs.append(tag+' '+str(k)+'\n')
    print(tag,j,round(figs[-1]['train']),round(figs[-1]['held']),flush=True)
 save9('matched',figs)
 put(work9/'matched.txt',''.join(blobs))
if __name__=='__main__':fair()
