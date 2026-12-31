from fit import *
lib2=ct.CDLL(str(root/'lab/wide.so'));solver=lib2.windows;solver.restype=None
def wide(b,old,table,width=16,lock=0,toll=0.,check=True):
 bm,bs,y,r=old;z=np.zeros((len(b.l),3));m=H(bm.copy());s=H(bs.copy());I=H(b.I);table=H(table);bm=H(bm);bs=H(bs)
 solver(len(b.l),*b.args,*ptr(I,bm,bs,table),int(b.view!=0),lock,width,ct.c_double(toll),*ptr(z,m,s))
 if check:
  assert np.array_equal(s,state(m,b.l,b.u,b.e,b.j))
  starts=b.j%width==0
  assert np.array_equal((2*(s%2)+((s//2)^(m%2)))[starts],(2*(bs%2)+((bs//2)^(bm%2)))[starts])
  assert not np.any((bm!=m)&(m>2))and np.all(m[b.e]>0)
  R,Y,_=apply(b,m,s,table)
  R+=np.add.reduceat((m!=bm).astype(float)*toll,b.e-b.l)
  assert np.allclose(z[:,1],R,atol=1e-7)
  assert np.allclose(z[:,0],R+np.add.reduceat(b.w[b.u]*(b.x-Y)**2,b.e-b.l),atol=1.e-7)
 return z,m,s
if __name__=='__main__':
 for i in (0,8):
  b=Batch(i);old=get(b,'best');bank=np.load(data/'policies.npz')['mix_pair']
  g=joint(b,old,bank)
  for w in [4,8,16,1024]:
   z=wide(b,old,bank,w)
   if w==4:assert np.allclose(z[0],g[0])
   print(i,w,compare(b,old,z,bank)['gain'])
