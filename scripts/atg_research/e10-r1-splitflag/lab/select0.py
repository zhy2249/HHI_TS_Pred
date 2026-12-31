from base import *
def bitset(m):
 z=np.zeros(82);z[list(m)]=1;return z
class Surface:
 def __init__(self,mode):
  a=np.load(root/'work/fisher.npz')
  self.h=np.stack([a[mode+'_'+c][:-1,:-1]for c in ['LB','RA']])
  self.g=np.stack([a[mode+'_'+c][-1,:-1]for c in ['LB','RA']])
 def scores(self,m):
  x=bitset(set(m))-bitset(ci)
  return (self.g@x+.5*x@(self.h@x).T)*1000000/math.log(2.)
 def best(self,st,pool,limit=30,cap=30,need=(ci,),depth=9,beam=4):
  # Generate whole-table swaps, removals and additions. No weight, gain, threshold, or offset is fitted.
  seen={frozenset(st)};base0=[set(st)]
  got=[]
  for j in range(depth):
   deck=[];changes=[]
   for m in base0:
    for a in sorted(m)+[-1]:
     for b in sorted(pool-m)+[-1]:
      if a==b:continue
      t=(m-{a})|({b}if b>=0 else set())
      if len(t)>limit or len(t)+len(ai&t)>cap:continue
      if j+1>=len(need)-1 and not all(t&g for g in need):continue
      if j+1==1 and len(need)==3 and not(t&(ai|bi)):continue
      k=frozenset(t)
      if k in seen:continue
      seen.add(k);deck.append(t);changes.append((a,b))
   if not deck:break
   data=np.array([bitset(z)-bitset(ci) for z in deck])
   z=(data@self.g.T+0.5*np.sum((data@self.h)*data,axis=2).T)*1e6/math.log(2)
   assert np.allclose(z[0],self.scores(deck[0]))
   s=z.mean(axis=1)+.20*(z.max(axis=1)-z.mean(axis=1))
   order=np.argsort(s,kind='stable')[:beam]
   base0=[deck[i]for i in order]
   got.extend((float(s[i]),list0(deck[i]),z[i].tolist(),deck[i],j+1) for i in order if all(deck[i]&g for g in need))
  return sorted(got,key=lambda t:(t[0],t[1]))
def show():
 u=Surface('bc');y=Surface('abc')
 for x in [u,y]:
  print('drop',[(names[i],list(np.round(x.scores(ci-{i})).astype(int)))for i in sorted(ci,key=lambda k:x.scores(ci-{k}).mean())[:6]])
 for label,surface,pool,must,cap in [('C',u,ci,(ci,),30),('BC-low',u,ci|{i for i in bi if not trail(i)},(bi,ci),30),('BC',u,bi|ci,(bi,ci),30),('AC',y,ai|ci,(ai,ci),60),('AC-tight',y,ai|ci,(ai,ci),30),('ABC',y,ai|bi|ci,(ai,bi,ci),60),('ABC-tight',y,ai|bi|ci,(ai,bi,ci),30)]:
  best=surface.best(ci,pool,cap=cap,need=must)
  if best:
   r=best[0];t=r[3]
   print(label,r[4],len(t),list(np.round(r[2]).astype(int)),'-',list0(ci-t),'+',list0(t-ci))
if __name__=='__main__':show()
