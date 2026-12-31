from identity import *
def props(h,w):
 s=scan(w,h);x=s%w;y=s//w;j=np.arange(w*h)
 # log frequency shell + raster-axis vs interior
 return (np.searchsorted([0,1,3,7,15,31,63,127,255,511],j)*2+((x==0)|(y==0))).astype('i4')
def pool(h):
 return (4*h[:,5]+np.searchsorted([23,29,35],h[:,4])).astype('i4')
def training():
 # old probability-frozen, for transform design only
 C=np.zeros((8,22,5,16));lx=np.zeros((2,4,32));ly=lx.copy();ll=np.zeros((2,4,4,1024))
 typ=np.zeros((2,2,3,2))
 for i in ids('learn'):
  for tags,x,r,q,z,e,f,p in chunks(i):
   n,h,w=q.shape;ix=pool(tags);last=tags[:,3];intra=tags[:,5]
   scan0=scan(w,h);zz=np.abs(q.reshape(n,-1)[:,scan0])
   y=np.zeros_like(zz)
   for t in [0,1]:
    a=zz[:,t::2]&1;y[:,t::2]=a[:,::-1].cumsum(1)[:,::-1]&1
   u=np.pad(y,((0,0),(0,2)))
   state=u[:,1:-1]+2*u[:,2:]
   j=np.arange(h*w);active=j[None,:]<=last[:,None]
   rr,jj=np.where(active);s=np.where(jj==last[rr],4,state[rr,jj])
   np.add.at(C,(ix[rr],props(h,w)[jj],s,np.minimum(zz[rr,jj],15)),1)
   x0,y0=scan0[last]%w,scan0[last]//w
   np.add.at(lx,(intra,w.bit_length()-3,x0),1);np.add.at(ly,(intra,h.bit_length()-3,y0),1)
   np.add.at(ll,(intra,h.bit_length()-3,w.bit_length()-3,last),1)
   lev=zz.sum(1);keep=(last>0)&((intra==1)|(max(h,w)<=16))
   np.add.at(typ,(intra[keep],(tags[keep,4]>=30).astype(int),np.searchsorted([6,32],lev[keep]),(tags[keep,7]>=5).astype(int)),1)
 co=C.sum((0,1),keepdims=True)+1;co/=co.sum(3,keepdims=True)
 g=C.sum(1,keepdims=True)+100*co;g/=g.sum(3,keepdims=True)
 cc=C+72*g;cc[:,:,4,0]=0;cc/=cc.sum(3,keepdims=True)
 R=-np.log2(np.maximum(cc,1e-16));R[:,:,:,1:]+=1.
 for j in range(2):
  for ht,h in enumerate([4,8,16,32]):
   for wt,w in enumerate([4,8,16,32]):
    p=scan(w,h);a=lx[j,wt,:w]+1;b=ly[j,ht,:h]+1
    xy=a[p%w]/a.sum()*b[p//w]/b.sum();y=ll[j,ht,wt,:w*h].copy()
    a=(y+200*xy)/(200+y.sum());a=0.85*xy+0.15*a
    ll[j,ht,wt,:w*h]=-np.log2(a)
 t=typ[0].sum(1,keepdims=True);typ[0]=t
 pr=(typ+4)/(typ.sum(-1,keepdims=True)+8)
 fees=-np.log2(pr)
 np.savez_compressed(model/'price.npz',rate=R,last=ll,fee=fees,cnt=C,flags=typ)
 print('activation p',pr[:,:,:,1].round(3))
if __name__=='__main__':training()
