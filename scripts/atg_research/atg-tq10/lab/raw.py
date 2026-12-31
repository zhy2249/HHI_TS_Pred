from pilot import *
def costs(a):
 c,d=a[:,:,:,0],a[:,:,:,1]
 return (c+d).min(-1), (c[:,0,None,:]+d).min(-1), (c+d[:,0,None,:]).min(-1)
def paid(y,w,idx=[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16]):
 x=y[:,idx]
 p=np.full(len(idx),1./len(idx))
 for itn in range(50):
  labels=(x-np.log2(p.clip(1e-100))).argmin(1)
  old=p;p=np.bincount(labels,w,minlength=len(idx))/w.sum()
  if max(abs(old-p))<1e-9:break
 return p
def diagnose(mode):
 tr=ids('learn');R=lambda i:100/int(points()[i-6]['whole_bits'])
 c=np.concatenate([np.load(cache/f'mat{mode}{i}.npy')for i in tr])
 w=np.concatenate([np.full(len(get(i,mode)[1]),R(i)/len(tr))for i in tr])
 print('implicit count fee',w.sum())
 for name,t in zip(['both','second','first'],costs(c)):
  G=t[:,:1]-t
  print(name,'oracle',w@G.max(1),'best fixed',np.max(w@G), 'threshold',[(round(float(g),3),round(float(w@np.maximum(0,G.max(1)-g)),3))for g in (1,2,3,4)])
  for ix in [[0,9],[0,11,12,13],list(range(len(ticks)))]:
   p=paid(t,w,ix);print(ix[-1],p.round(4),w@(G[:,ix]+np.log2(p.clip(1.e-99))).max(1))
if __name__=='__main__':
 for m in ['fixed','occupied']:diagnose(m)
