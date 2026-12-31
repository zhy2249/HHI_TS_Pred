from design import *
# C is four-state Current, A is entry-only, B is dual, F is a stronger tilt, R is separate even DC redemption.
def forms():
 for j,(a,b,l)in enumerate([(0,0,0),(0,0,-128),(32,-64,-128),(64,-32,-128),(64,-96,-128),(0,-64,-128)]):
  h=dict(par=(a,b),launch=(0,l))
  for near,bias in [(1.5,0),(1.5,.25),(1.625,.25),(1.75,.25),(1.875,.25),(2.,.25),(1.5,.375)]:
   yield 'CABIHF'[j],dict(style=2,bias=bias,near=near,**h)
def calc(i):
 b=Batch(i);out=[]
 area=b.d[b.u]*b.d[b.u]*b.w[b.u];x=abs(b.x)*b.q[b.u]
 for p in ['occ','r']:
  current=b.solve(style=1,rate=p)
  for name,kw in forms():
   v=b.solve(**kw,rate=p);lz=kw['near']
   out.append(dict(i=i,name=name,price=p,bias=kw['bias'],near=lz,g=b.gain(current,v),length=len(b.x),old=np.sum(x<1.5),new=np.sum(x<lz),first=sum((x[b.e]<lz)&(x[b.e]>=1.5)),n=len(b.l)))
 return out
if __name__=='__main__':
 with ProcessPoolExecutor(5)as f:r=sum(f.map(calc,ids('learn','select')),[])
 write('screen',r)
 for role in ('learn','select'):
  for name in 'CABIHF':
   v=[q for q in r if q['i']in ids(role) and q['name']==name]
   print(role,name,np.array([[np.mean([q['g'] for q in v if q['price']==p and q['bias']==w['bias']and q['near']==w['near']])for nm,w in forms()if nm==name]for p in ['occ','r']]).round(4))
