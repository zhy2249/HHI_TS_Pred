from array13 import *
lib=ct.CDLL(str(root/'lab/map.so'));fn=lib.costs;fn.restype=None
def raw(b,mode=0,shape=0,delta=0,g=0,st=0,trust=0.,trace=False):
 z=np.empty((len(b.l),4,4,2))
 m=np.full((len(b.x),4),-2,'i4')if trace else None
 fn(len(b.l),*b.args,int(b.view>0),int(st),g,mode,shape,delta,ct.c_double(trust),ct.c_void_p(z.ctypes.data),None if m is None else ct.c_void_p(m.ctypes.data))
 return (z,m) if trace else z
def proj(res):
 return res[:,:,0].min(-1)
# M by terminal state, enumeration of affine maps in 2 bits.
sw=lambda s:2*(s%2)+(s//2)
def maps():
 for u,v in [(1,2),(2,1),(3,3),(0,1),(2,0),(1,1),(1,3),(2,3),(3,2),(3,1)]:
  for off in [0,1,2,3]:
   yield f'{u}{v}{off}',np.array([off,off^u,off^v,off^u^v])
def price(z,m):
 return z[:,m,np.arange(4),0].min(1)
def basic(i):
 a=[]
 for view in [0]if i<6 else [0,1]:
  b=Batch(i,view)
  y=raw(b)[:,0,:,0].min(1)
  for g in range(1,10):
   j=raw(b,g=g)[:,0,:,0].min(1)
   a.append(dict(i=i,v=view,g=g,m=0,t=0,h=0,r='-',value=b.gain(y,j)))
  for m,t,q in [(1,0,32),(1,0,8),(1,1,32),(1,1,16),(2,0,4),(2,1,8),(2,3,6),(3,0,4),(4,0,4),(5,0,4),(6,0,4)]:
   w=raw(b,m,t,q)
   for k,idx in maps():
    a.append(dict(i=i,v=view,g=0,m=m,t=t,h=q,r=k,value=b.gain(y,price(w,idx))))
 return a
if __name__=='__main__':
 import sys
 ii=[0,1,2,3,6,7,9,10,12,13] if 'quick'in sys.argv else list(range(4))+ids('learn')
 with ProcessPoolExecutor(4)as ex:q=list(ex.map(basic,ii))
 write('phase',sum(q,[]))
 for start,view in [(0,0),(4,0),(4,1)]:
  t=[[r for r in z if r['v']==view]for z in q[start:len(q)if start else 4]];z=t[0]
  val=np.mean([[r['value']for r in a]for a in t],0)
  print(start,view,val[:9].round(4))
  for id0 in range(9,len(z),40):
   a=val[id0:id0+40];r=z[id0+a.argmax()];print(r['m'],r['t'],r['h'],r['r'],a.max().round(5),a.mean().round(5))
