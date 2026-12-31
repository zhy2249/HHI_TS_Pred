from guards import *
def gconfig(m,In):
 x=np.array([int(t['delta'])for t in read(T/'model.csv')if int(t['mode'])==m]).reshape(2,4,4)[int(In)]
 return dict(par=tuple(x[1]),launch=tuple(x[0]),dc=[tuple(x[2]),tuple(x[2]),tuple(x[3])if m else tuple(x[2]),tuple(x[2])],variant=[9,0,4][m],alt='02131320'if m==2 else C,style=2,bias=.25,near=1.75)
def proc(b,style,rate):
 ref=b.solve(style=style,rate=rate);out={}
 for m in range(3):
  g=ref.copy()
  for intra in [0,1]:
   conf=gconfig(m,intra)
   x=b.solve(**replace(conf,style=style if style!=1 else 2,rate=rate))
   g[b.I==intra]=x[b.I==intra]
  out['G'+str(m)]=b.gain(ref,g)
 return out
def go(i):
 b=Batch(i)
 return [dict(i=i,style=style,rate=p,**proc(b,style,p))for style,p in [(1,'occ'),(1,'flat'),(0,'occ'),(3,'occ')]]
if __name__=='__main__':
 with ProcessPoolExecutor(5)as f:ls=sum(f.map(go,range(32)),[])
 write('gscore',ls)
