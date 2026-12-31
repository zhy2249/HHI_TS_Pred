from family import *
def pricing(y,w):
 # binary ideal code. action 0 retained, action 1 selects one other basis. Exact maximum over all frequencies for the sample.
 b=np.r_[0.,np.cumsum(w[np.argsort(-y)])];b=b/b[-1]
 def ent(p):
  return -p*np.log2(p.clip(1e-99))-(1-p)*np.log2((1-p).clip(1e-99))
 ix=np.argsort(-y);seq=np.r_[0,np.cumsum(w[ix]*y[ix])]-ent(b)*w.sum()
 k=seq.argmax();return b[k],seq[k]
def gauge(z,h,tx):
 # true old versus each paired angle
 c,d=z[:,:,:,0],z[:,:,:,1];base=z[:,0].sum(-1).min(1);R=np.arange(len(z))
 top=np.empty((len(base),len(tx)))
 for k,(i,j)in enumerate(tx):top[:,k]=base-(c[:,i]+d[:,j]).min(1)
 return top
def fold(mode,ii):
 z=[np.load(cache/f'mat{mode}{i}.npy')for i in ii];w=np.concatenate([np.full(len(t),100/(int(points()[i-6]['whole_bits'])*len(ii)))for i,t in zip(ii,z)])
 h=np.vstack([get(i,mode)[1]for i in ii]);return np.concatenate(z),h,w
def main(mode):
 z,h,w=fold(mode,ids('learn'))
 v,g,x=fold(mode,ids('select'))
 tx=[(i,j)for i in range(len(ticks))for j in range(len(ticks)) if i==0 or j==0 or abs(ticks[i])==abs(ticks[j])]
 a=gauge(z,h,tx);q=gauge(v,g,tx)
 out=[]
 for k,(i,j) in enumerate(tx):
  y=a[:,k];p,score=pricing(y,w)
  util=lambda q,p:np.maximum(np.log2(max(1.e-99,1-p)),q+np.log2(max(1.e-99,p)))
  out.append(dict(mode=mode,c=ticks[i],d=ticks[j],before=w@y,free=w@y.clip(0),value=score,p=p,hold=x@util(q[:,k],p),holdfree=x@q[:,k].clip(0)))
 for t in ['free','value']:print(mode,t,max(out,key=lambda q:q[t]))
 return out
if __name__=='__main__':save('paid',sum(map(main,['fixed','occupied']),[]))
