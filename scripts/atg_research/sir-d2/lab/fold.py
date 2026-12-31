from base import *
import numpy as np
unit=math.log(2)/64
def read(name):
 a=(models/(name+'.txt')).read_text().splitlines();terms=[];bias={};i=0
 while i<len(a):
  g,n,b=a[i].split();g=int(g);bias[g]=float(b)/unit;i+=1
  for j in range(int(n)):
   s=a[i].split();i+=1;d=int(s[0]);sz=1<<d
   assert len(s)==1+d+2*sz
   terms.append((g,list(map(int,s[1:1+d])),np.array(s[1+d:1+d+sz],float)/unit,np.array(s[-sz:],float)))
 return terms,bias
def canonical(terms,style):
 p=[];rows=[];wt=[];flip=[];groups=[]
 for g,idx,u,h in terms:
  n=len(idx);groups.append(g);z=np.arange(1<<n);w=h+max(h.mean()*.02,.05);m=[]
  for i in range(n):
   a=z[(z>>i&1)==0];b=a+(1<<i)
   d=u[b]-u[a];ww=1/(1/w[a]+1/w[b])
   m.append(((d*d*ww).sum()/ww.sum(),int((d*ww).sum()<0),i))
  if style=='weak':m.sort()
  elif style=='raw':m=[(0,0,i)for i in range(n)]
  elif style=='strong':m.sort(reverse=True)
  else:raise ValueError(style)
  ind=sum((((z>>j)&1)^v)<<i for j,(_,v,i)in enumerate(m))
  assert len(set(ind))==len(z)
  p.append([idx[i]for _,_,i in m]);flip.append(sum(v<<j for j,(_,v,i)in enumerate(m)));rows.append(u[ind]);wt.append(w[ind]/w.mean())
 return np.array(groups),np.array(p),np.array(flip),np.array(rows),np.array(wt)
def nearest(y,w,c):
 out=[];cc0=np.asarray(c,dtype=float)
 for i in range(0,len(y),512):
  a=y[i:i+512];h=w[i:i+512]
  dist=h@(cc0*cc0).T-2*(a*h)@cc0.T
  out.extend(np.argmin(dist,axis=1))
 return np.array(out)
def learn(y,w,m,clip,niter=16):
 # weighted farthest-residual initialization, then solve each shared cell exactly for fixed assignments
 c=[np.zeros(y.shape[1])];loss=np.full(len(y),np.inf);own=y.round().clip(-clip,clip);floor=((y-own)**2*w).sum(1);chosen=set()
 for i in range(1,m):
  loss=np.minimum(loss,((y-c[-1])**2*w).sum(1))
  rank=loss-floor
  j=np.argmax(rank)
  if rank[j]<=1e-10: c.append(np.zeros(y.shape[1]))
  else:
   c.append(own[j]);chosen.add(j)
 c=np.array(c)
 for _ in range(niter):
  code=nearest(y,w,c)
  for j in range(y.shape[1]):
   z=np.bincount(code,w[:,j],minlength=m)
   b=np.bincount(code,w[:,j]*y[:,j],minlength=m)
   c[1:,j]=np.clip(np.rint(np.divide(b,z,out=c[:,j].copy(),where=z>0)),-clip,clip)[1:]
 return c
def encode(name,kind,style='weak'):
 terms,bias=read(name)
 g,ii,flip,y,w=canonical(terms,style)
 n,width=y.shape;depth=ii.shape[1];assert width==1<<depth
 k=int(kind[0]);B=int(kind[1:]);q0=np.zeros(n,dtype=int);cc0=[];co0=[]
 if k==0:
  lim=(1<<(B-1))-1
  cost=(w[None]*(y[None]-np.rint(y[None]/np.array([1,2,4,8,16])[:,None,None]).clip(-lim,lim)*np.array([1,2,4,8,16])[:,None,None])**2).sum(2)
  q0=cost.argmin(0);scale=2**q0[:,None]
  co0=np.rint(y/scale).clip(-lim,lim).astype(int);pred=co0*scale
  codebytes=n*width*B//8;books=0
 else:
  size=1<<k
  assert depth>=k
  high=width//size
  # Normalize each channel by a dyadic scale. A single learned codebook serves all readers.
  def deploy(c):
   best=np.full(n,np.inf);co=np.zeros((n,high),dtype=int);sc=q0.copy()
   for j in range(6):
    ids=nearest((y/2**j).reshape(-1,size),w.reshape(-1,size),c).reshape(n,high)
    delta=((y-2**j*c[ids].reshape(n,width))**2*w).sum(1)
    better=delta<best;best[better]=delta[better];sc[better]=j;co[better]=ids[better]
   return co,sc
  q0=np.rint(np.log2(np.maximum(np.sqrt(((y*y*w).sum(1))/w.sum(1)),.1)/3)).clip(0,5).astype(int)
  sc=2**q0[:,None]
  cc0=learn((y/sc).reshape(-1,size),w.reshape(-1,size),1<<B,15)
  for _ in range(7):
   co0,q0=deploy(cc0);mult=2**q0[:,None]
   target=(y/mult).reshape(-1,size);hh=(w*mult**2).reshape(-1,size)
   code=co0.ravel()
   for i in range(size):
    z=np.bincount(code,hh[:,i],minlength=1<<B);b=np.bincount(code,hh[:,i]*target[:,i],minlength=1<<B)
    cc0[1:,i]=np.rint(np.divide(b,z,out=cc0[:,i].copy(),where=z>0)).clip(-15,15)[1:]
  co0,q0=deploy(cc0)
  pred=cc0[co0].reshape(n,width).astype(int)*2**q0[:,None]
  codebytes=math.ceil(n*high*B/8);books=(1<<B)*size*5//8
 err=((y-pred)*w).sum(1)/w.sum(1)
 offsets={h:round(bias[h]+err[g==h].sum())for h in bias}
 return g,ii,flip,q0,co0,np.array(cc0,dtype=int),pred,offsets,codebytes,books
def emit(name,kind,style='weak',target=None):
 g,ids,flip,sc,co0,cb,weights,bias,codebytes,books=encode(name,kind,style)
 nm=target or (name+'_'+kind+('_'+style if style!='weak'else''))
 lines=[];sz=ids.shape[1]
 for group in sorted(bias):
  kk=np.flatnonzero(g==group);lines.append(f'{group} {len(kk)} {bias[group]}')
  for i in kk:lines.append(' '.join(map(str,[sz,flip[i],*ids[i],*weights[i]])))
 write(models/(nm+'.eval'),'\n'.join(lines)+'\n')
 np.savez_compressed(models/(nm+'.npz'),group=g.astype('u1'),test=ids.astype('u1'),flip=flip.astype('u1'),scale=sc.astype('u1'),code=co0.astype('i2'),book=cb.astype('i1'),offset=np.array([bias.get(i,0)for i in range(20)],dtype='i2'))
 z=[]
 for group in sorted(bias):
  kk=np.flatnonzero(g==group)
  z.append(dict(name=nm,f=group,channels=len(kk),tests=sz*len(kk),unique=len(np.unique(ids[kk])),codebook=int(kind[0])!=0))
 n=len(g)
 rows=dict(name=nm,source=name,kind=kind,style=style,channels=n,depth=sz,bits=int(kind[1:]),lane=1<<int(kind[0]),code_B=codebytes,book_B=books,payload_B=codebytes+books,coefficient_B=math.ceil((3*n)/8)+40+codebytes+books,described_B=math.ceil(n*(sz*8+3+sz)/8)+40+codebytes+books+40,unique=sum(x['unique']for x in z))
 save(t/(nm+'_layout.csv'),z);save(t/(nm+'_profile.csv'),[rows]);print(nm,rows['channels'],rows['unique'],rows['coefficient_B'],flush=True)
if __name__=='__main__':
 for nam in sys.argv[1:]:
  for kind in ['08','04','24','36']:emit(nam,kind)

