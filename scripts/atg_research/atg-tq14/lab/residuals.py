"""Project saved numeric error fields only. No pixel re-synthesis or stream access."""
from dataset import *
@lru_cache(None)
def dct(n):
 j=np.arange(n);c=np.cos(np.pi/n*j[:,None]*(j+.5))*np.sqrt(2/n);c[0]=np.sqrt(1/n);return c
def one(i):
 k=point(i);p=P(os.environ['D'])/'data'/k['case'];meta=js(p/'start.json')
 assert sha(p/'tu.bin')==meta['hash']==k['data_sha']and meta['reference']==k['recon_sha']and meta['stream']==k['stream_sha']
 assert sha(p/'rdo.bin')==k['rdo_sha']and sha(p/'post.i16')==k['post_sha']
 A=np.fromfile(p/'tu.bin','<i4');B=np.fromfile(p/'rdo.bin','<i2');post=np.memmap(p/'post.i16',mode='r',dtype='<i2').reshape(meta['n'],meta['h'],meta['w'])
 table={};a=u=m=0
 while a<len(A):
  h=A[a:a+26];f,x,y,w,d=map(int,h[:5]);n=w*d;a+=26
  q=A[a:a+n*6].reshape(n,6);a+=6*n
  if h[12]:continue
  assert np.array_equal(h[:5],B[u:u+16].view('i4')[:5])
  z=q[:,0]-q[:,1];e=z-B[u+16:u+16+n];u+=16+n
  if not(h[11] or h[15]or h[16]):table.setdefault((w,d),[]).append((q[:,3],z,e,post[f,y:y+d,x:x+w].ravel(),h[6]))
  m+=1
 assert a==len(A)and u==len(B)
 X,O,L,W,*_=inp(i)
 r=0;v=[];ma=0
 for (w,d),t in table.items():
  xy=stencil(w,d)[0];scan=xy[:,0]+w*xy[:,1]
  N=w*d;step=max(1,250000//N)
  for j in range(0,len(t),step):
   group=t[j:j+step];lim=np.array([s[4]for s in group]);mask=np.arange(N)[None,:]<=lim[:,None]
   def project(key):
    t0=np.stack([z[key]for z in group])
    b=((dct(d)@t0.reshape(-1,d,w))@dct(w).T)*(32/np.sqrt(N))
    return b.reshape(-1,N)[:,scan][mask]
   o=np.stack([z[0]for z in group])[:,scan][mask]
   m0=r+len(o);assert np.array_equal(o,O[r:m0])
   err=abs(project(1)-X[r:m0]);ma=max(ma,float(err.max()));assert ma<1.e-7
   v.append(np.stack([project(2),project(3)],1));r=m0
 assert r==len(X)
 P0=np.vstack(v).astype('f4')
 np.savez_compressed(data/f'errors{i}.npz',v=P0)
 return dict(i=i,n=m,tu=len(L),slots=r,unoccupied=int(np.sum(O==0)),diff=ma)
if __name__=='__main__':
 with ProcessPoolExecutor(3)as ex:r=list(ex.map(one,ids()))
 write('residuals',r,data)
