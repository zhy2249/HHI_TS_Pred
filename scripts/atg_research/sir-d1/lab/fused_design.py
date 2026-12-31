from lifetime import *
def banks():
 v=iter((meta/'keep.txt').read_text().split())
 while name:=next(v,None):
  n=int(next(v));a={}
  for i in range(n):
   c,j,h,w=[int(next(v))for _ in range(4)];a[c,j,h]=w
  yield name,a
def mixbase():
 xs=[np.fromfile(meta/f'classes{m}.dat',dtype='<u2').reshape((4,U))for m in (508,567)]
 return [pairs(x,y)for x,y in zip(*xs)]
def keep0():
 # The switch is a task choice, never a test for trace availability at runtime.
 exact={6,10,12,14};net=dict(banks());common=mixbase()
 pref={};profiles={}
 for x in ['all','common','unshared','select','compact','mini','sig38','sig12','sig1']:
  pref[x]=net[x]
 for x,y in [('known','all'),('fixed','common'),('low','compact'),('tiny','mini')]:
  pref[x]={k:v for k,v in net[y].items()if F[k[0]] in exact}
 for x,y in [('noSig','fixed'),('onlyShared','common')]:
  pref[x]={k:v for k,v in pref[y].items()if F[k[0]]!=12}
 # Aggregate before or after exposure of the most recent truth.
 for x,y in [('pre','fixed'),('smallPre','low'),('tinyPre','tiny'),('preAll','all'),('preSig','sig38')]:
  z=pref[y];tmp={}
  for (c,j,h),v in sorted(z.items()):
   if j or not h:tmp[c,j,h]=2*v;continue
   w=v+z.get((c,j,h^1),0)
   if w:tmp[c,j,h]=tmp[c,j,h^1]=w
  pref[x]=tmp
 out=[];lines=[]
 for name,m0 in pref.items():
  early=name in ('pre','smallPre','tinyPre','preAll','preSig')
  z,cla=counts0(common,m0)
  first={(c,h//2)if early else (c,h)for c,j,h in m0 if j==0}
  assert not early or all(w==m0.get((c,j,h^1),0)for (c,j,h),w in m0.items()if j==0 and h)
  rows=len(set((c,j)for c,j,h in m0));fns=sorted(set(F[c]for c,j,h in m0))
  rcount=sum(1 for c,j,h in m0 if j)+len(first)
  out.append(dict(name=name,raw=len(m0),records=rcount,rows=rows,targets=len(set(k[0]for k in m0)),early=int(early),known=int(set(fns)<=exact),inputs=' '.join(map(str,fns)),classes=' '.join(map(str,z)),slots=sum(map(lg,z)),radix=lg(math.prod(z)),widest=max(map(abs,m0.values()))))
  lines.append(f'{name} {len(m0)} {int(early)} {int(set(fns)<=exact)}\n')
  for (c,j,h),v in sorted(m0.items()):lines.append(f'{c} {j} {h} {v}\n')
 save('models',out);write(meta/'struct.txt',''.join(lines))
def profiles0():
 v=iter((meta/'struct.txt').read_text().split())
 while name:=next(v,None):
  n,early,exact=(int(next(v))for i in range(3));z={}
  for _ in range(n):
   c,j,h,w=[int(next(v))for i in range(4)]
   if early and j==0:
    k=(c,j,h//2)
    if k in z:assert z[k]==w
    z[k]=w
   else:z[c,j,h]=w
  yield name,early,exact,z
if __name__=='__main__':keep0()
