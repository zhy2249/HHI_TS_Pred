from initial import *
fn=ct.CDLL(str(root/'lab/four.so')).joint;fn.restype=None
def keys4(b,m,s):
 u,e,j,k,same,full=coords4(b.l)
 a=m.clip(0,2);v=a[k]
 key=((((((2*b.I[u]+(j==b.l[u]))*2+(j%4<2))*3+a)*3+v)*2+s%2)*2+s[k]%2)
 valid=(m<=2)&(m[k]<=2)&same&((m+m[k])>0)
 return u,k,key,valid
empty=np.zeros(288,'i4')
def joint(b,old,table=empty,lock=0,radius=-1,trace=False):
 m,s,y,r=old;table=H(table)
 k=np.zeros((len(b.l),3))
 bm=H(m);bs=H(s);I=H(b.I)
 cand=np.zeros(len(b.o),'i4');st=cand.copy()
 fn(len(b.l),*b.args,*ptr(I,bm,bs,table),int(b.view!=0),lock,radius,ct.c_double(0.),*ptr(k,cand,st))
 assert np.array_equal(st,state(cand,b.l,b.u,b.e,b.j))
 assert np.all(cand[b.e]>0)
 pos=np.where(b.j%4==0)[0]
 assert np.array_equal((2*(st[pos]%2)+((st[pos]//2)^(cand[pos]%2))),(2*(s[pos]%2)+((s[pos]//2)^(m[pos]%2))))
 assert not np.any((m!=cand)&(cand>2)) if radius<0 else True
 if trace:
  R,Y,ind=apply(b,cand,st,table)
  assert np.allclose(k[:,1],R,atol=1e-7)
  assert np.allclose(k[:,0],R+np.add.reduceat(b.w[b.u]*(b.x-Y)**2,b.e-b.l),atol=1.e-7)
 return k,cand,st
def apply(b,m,s,table):
 u,peer,key,valid=keys4(b,m,s)
 v=center(np.where(m,2*m-s%2,0),b.d[u])
 delta=np.where(valid,table[key],0)
 y=np.clip(v+np.sign(delta)*np.floor(abs(delta)*b.d[u]/64+.5),np.where(m,1,-32767),32767)
 orient=np.where(b.x<0,-1,1)
 one=valid&((m==0)|(m[peer]==0))
 orient[one]=np.where(b.x*y+b.x[peer]*y[peer]<0,-1,1)[one]
 y*=orient
 return np.add.reduceat(fees(b,s,m),b.e-b.l),y,valid
def labels(b,m,s,ang=True):
 u,k,key,permit=keys4(b,m,s)
 # zero sites use the transmitted sign of the other position
 sign=np.where(b.x<0,-1,1)
 sign[m==0]=sign[k][m==0]
 if b.view:
  permit&=m>0
  sign=np.sign(b.o)
 if not ang:permit&=m>0
 return u,k,key,permit,sign
def compare(b,old,trial,table):
 m,s,y,r=old;k,M,S=trial
 oldD=np.add.reduceat((abs(b.x)-y)**2*b.w[b.u],b.e-b.l)
 oldR=np.add.reduceat(r,b.e-b.l)
 g=oldD+oldR-k[:,0];ar=oldR-k[:,1];dp=oldD-(k[:,0]-k[:,1])
 r0,y0,_=apply(b,m,s,table)
 fixed=oldD-np.add.reduceat((b.x-y0)**2*b.w[b.u],b.e-b.l)
 assert np.all(g>=fixed-1e-6),(np.min(g-fixed),b.i)
 add=(m==0)&(M>0);rem=(m>0)&(M==0)
 put=np.add.reduceat(add.astype(int),b.e-b.l);drop=np.add.reduceat(rem.astype(int),b.e-b.l)
 touch=np.add.reduceat((m!=M).astype(int),b.e-b.l)
 def pc(v):return pct(b.i,v.sum())
 return dict(gain=pc(g),R=pc(ar),D=pc(dp),fixed=pc(fixed),reselect=pc(g-fixed),n=len(g),change=int(sum(touch>0)),more=int(sum(put>drop)),less=int(sum(put<drop)),move=int(sum((put>0)&(drop>0))),amp=int(sum((put+drop==0)&(touch>0))),Kdiff=pc(g[put!=drop]),front=pc(g[b.p==0]),other=pc(g[b.p>0]),win=pc(g.clip(min=0)),loss=pc(g.clip(max=0)),work=int(sum(k[:,2])))
if __name__=='__main__':
 for i in [0,7]:
  for v in [0,1] if i else [0]:
   b=Batch(i,v);y=get(b,'best')
   q=joint(b,y,trace=True);print(i,v,compare(b,y,q,empty)['gain'])
   table=np.random.default_rng(1).integers(-8,9,len(empty),dtype='i4')
   q=joint(b,y,table,trace=True);print(i,v,compare(b,y,q,table)['gain'])
