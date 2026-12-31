from fused_design import *
def group(c):
 # Existing selection by context is enough for every decision below.
 if F[c]==18:return 0 # filter
 if 1296<=c<=1298:return 1 # joint chroma
 if F[c]==12:return 2 # significance
 if F[c]==10:return 3 # position
 if F[c]==6:return 4 # prediction
 if F[c]==14:return 5 # LFNST
 return 6
def design():
 b=mixbase();order=benefits();e,_=sparse()
 baseK=[int(max(x)+1)for x in b]
 cap=[(1<<lg(k))-k for k in baseK]
 single=[np.bincount(v)[v]==1 for v in b]
 free={int(h):sum(bool(x[j])for x in single)for j,h in enumerate(labels)}
 a=[];models=[];notes=[]
 for method,allow,n_sig,nshared,early,bind in [
 ('off',[],0,0,0,1),('replace',[0,1],0,0,0,1),('front',[0,1],0,0,1,1),
 ('D0',[0,1,3,4],0,160,1,1),('D1',[0,1,2,3,4],1,160,1,1),('D2',[0,1,2,3,4],2,160,1,1),('D4',[0,1,2,3,4],4,160,1,1),
 ('D4y',[0,1,2,3,4],4,160,0,1),('D4r',[0,1,2,3,4],4,160,1,0),
 ('full',[0,1,2,3,4],4,4608,1,1),('fullr',[0,1,2,3,4],4,4608,1,0),
 ('keep14',[0,1,2,3,4,5],4,4608,1,1),
 ('L1',[0,1,2],1,0,1,1),('L2',[0,1,2],2,0,1,1),('L4',[0,1,2],4,0,1,1),
 ('C0',[0,1,3,4],0,48,1,1),('C1',[0,1,3,4,2],1,48,1,1)]:
  raw={k:v for k,v in e.items()if group(k[0])in allow}
  z=[k for k in raw if group(k[0])<2 or group(k[0])==2 and k[1]<n_sig]
  z+=sorted([k for k in raw if group(k[0])>=3],key=lambda k:(-order[k],k))[:nshared]
  val={int(h):[0]*4 for h in labels}
  def cost(k):return order[k]*(4 if group(k[0])<3 else 1)
  for k in z:val[k[2]][k[1]]+=cost(k)
  dep=solve(free,val,cap)if bind else{h:4 for h in free}
  keep={k:e[k]for k in z if k[1]<dep[k[2]]}
  weight={}
  for (c,j,h),x in sorted(keep.items()):
   if early and j==0 and h>0:
    v=x+keep.get((c,0,h^1),0)
    if v:weight[c,j,h]=weight[c,j,h^1]=v
   else:weight[c,j,h]=x*(1+early)
  cc0,cls=counts0(b,weight)
  widths=' '.join(map(str,map(lg,cc0)))
  if bind:assert widths=='12 9 9 8'
  charged=[sum(free[h]<=j<dep[h]for h in dep)for j in range(4)]
  if early:
   assert all(weight.get((c,0,h^1),0)==v for (c,j,h),v in weight.items()if h and not j)
  actual={(c,j,h//2 if j==0 and early else h):w for (c,j,h),w in weight.items()}
  physical=len(actual)
  models.append(dict(method=method,allow=' '.join(map(str,allow)),sig_depth=n_sig,extra_cap=nshared,early=early,bound=bind,prior_candidates=len(z),kept=len(keep),records=physical,classes=' '.join(map(str,cc0)),slots=sum(map(lg,cc0)),radix=lg(math.prod(cc0)),cost=' '.join(map(str,charged)) if bind else '',targets=len(set(k[0]for k in actual)),queries=len(set(k[:2]for k in actual)),max_weight=max(map(abs,actual.values()),default=0)))
  for g in range(6):
   notes.append(dict(method=method,part=g,candidates=sum(group(k[0])==g for k in z),kept=sum(group(k[0])==g for k in keep),physical=sum(group(k[0])==g for k in actual)))
  a.append(f'{method} {len(weight)} {early}\n')
  a.extend(f'{c} {j} {h} {v}\n'for (c,j,h),v in sorted(weight.items()))
  if method in ('D4','D2','L1','C0','D0','full'):
   np.array(cls,dtype='<u2').tofile(meta/(method+'.dat'))
 save('designs',models);save('members',notes);write(meta/'replacement.txt',''.join(a))
def plans():
 v=iter((meta/'replacement.txt').read_text().split())
 while (name:=next(v,None))is not None:
  n,early=(int(next(v))for i in range(2));z={}
  for _ in range(n):
   c,j,h,w=[int(next(v))for i in range(4)]
   z[c,j,h//2 if j==0 and early else h]=w
  yield name,early,z
if __name__=='__main__':design()
