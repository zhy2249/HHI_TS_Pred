"""Numerical observations only. No executable or stream input."""
from dataset import *
def load_old(i):
 m=read(data/'inputs_q.csv')[i];k=m['case'];src=P(os.environ['Q'])
 A0=src/'materials/detail'/k;M=src/('m1' if i<4 else 'validation')/k
 assert sha(A0/'audit.csv')==m['sha_audit'] and sha(A0/'prices.npz')==m['sha_prices']
 assert sha(M/'paths.csv')==m['identity_table']==js(M/'receipt.json')['table']
 assert js(M/'receipt.json')['hash']==m['stream'] and js(M/'receipt.json')['recon']==m['reconstruction']
 z=np.load(A0/'prices.npz')['price'].T;f=read(A0/'audit.csv')
 h=np.loadtxt(M/'paths.csv',skiprows=1,delimiter=',',dtype='i8',usecols=(0,1,2,3,4,11,12,15,16,17,18,22,23,24,19,20,21,8,13,14))
 x,o,l,w,d,p,I,ty,n=inp(i);u,e,j=coords(l)
 sig=(np.bincount(u,abs(o)*(j%2==0)).astype(int)%2)+2*(np.bincount(u,abs(o)*(j%2==1)).astype(int)%2)
 meta=[];v=[]
 for r in f:
  visit=int(r['visit']);t=int(r['id']);a,b=np.searchsorted(h[:,0],[visit,visit+1]);off=int(r['offset']);size=int(r['cand'])
  q=h[a:b];assert b-a==size and (q[:,1]==t).all() and np.array_equal(q[:,2:14],z[off:off+size])
  assert q[0,2]==0 and q[0,7]==l[t] and q[0,8]==np.count_nonzero(o[e[t]-l[t]:e[t]+1])
  assert np.all(q[q[:,10]==0,3][1:]==sig[t])
  assert np.all(q[:,10]>=q[:,9])and np.all(q[:,9]>=abs(q[:,8]-q[0,8]))
  assert np.all(q[:,9]%2==(q[:,8]-q[0,8])%2)
  assert np.all(q[:,15]-q[:,14]+1>=q[:,10])
  assert np.all(q[q[:,10]>0,14]>=0)
  v.append(q[:,[2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19]])
  meta.append([t,p[t],int(sig[t]),int(ty[t]),int(n[t]),off,size,float(r['lam']),float(r['weight'])])
 v=np.vstack(v);zz=np.array(meta)
 assert abs(v).max()<2**60
 assert np.allclose(np.bincount(zz[:,0].astype(int),zz[:,8]),1)
 np.savez_compressed(data/f'rows{i}.npz',a=v.T,m=zz)
 return dict(i=i,case=k,whole=bits(i),tu=len(l),entries=len(zz),rows=len(v),same=int((v[:,1]==np.repeat(zz[:,2],zz[:,6].astype(int))).sum()),source=m['identity_table'],receipt=m['sha_prices'])
if __name__=='__main__':
 with ProcessPoolExecutor(3)as ex:res=list(ex.map(load_old,range(6)))
 write('ingest',res,data)
