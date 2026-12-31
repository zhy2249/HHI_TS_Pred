from run import *
def cal():
 cnt=np.zeros((4,80,16))
 for i in ids('learn'):
  b=Batch(i);j,m,s,y=b.solve(style=3,trace=True)
  np.add.at(cnt,(s,b.k,m.clip(0,15)),1)
 pooled=cnt.sum(0);p=pooled.sum(0)+1;prior=p[1:]/p[1:].sum()
 # same magnitude model as before. Only occupancy conditions on the state
 t=cnt.copy();t[0]=t[2]=cnt[0]+cnt[2]
 zn=t[:,:,0];non=t[:,:,1:].sum(2);total=non+zn
 p1=(pooled[:,1:].sum(1)+12)/(pooled.sum(1)+24)
 v=(non+48*p1)/(total+48);pen=np.clip(1+np.log2((1-v)/v),-2,8)
 penal=np.clip(1+np.log2((1-p1)/p1),.25,6.5);pen[:,1::2]=1;penal[1::2]=1
 # Include the state-dependent price of a zero. Cancelling it globally would give the wrong comparison.
 u=np.tile(np.load(B/'rates.npy'),(4,1,1));u[:,:,1:]+=(pen-penal)[:,:,None]
 z=-np.log2(1-v);z[:,1::2]=0;u+=z[:,:,None]
 # fully normalized, including every zero, pooling positive values into {1..14,>=15}
 exact=u.copy()
 whole=1+np.log2((1-v)/v);whole[:,1::2]=1
 exact[:,:,1:]+=(whole-pen)[:,:,None]
 # original smoothing used a monotone envelope. Undo that for the independent occupancy audit.
 pm=(pooled[:,1:]+128*prior)/(pooled[:,1:].sum(1)[:,None]+128)
 exact[:,:,1:]=z[:,:,None]+whole[:,:,None]-np.log2(pm)
 np.save(B/'exact.npy',exact.reshape(-1,16))
 np.save(B/'condition.npy' ,u.reshape(-1,16))
 write('occ',[dict(state=s,key=k,count=int(cnt[s,k].sum()),p=v[s,k],r0=u[s,k,0],r1=u[s,k,1],r2=u[s,k,2])for s in range(4)for k in range(80)])
if __name__=='__main__':cal()
