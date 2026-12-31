from solve import *
slots=sources[:]+[r['key'] for r in targets]+[f'N{x}_edge'for x in range(1,10)]+'askip apolar amode row astage asize arc cell'.split()
def desc(i):
 if i<99:return i//3,(3,7,11)[i%3]
 if i<191:return 33+(i-99)//2,(3,7)[(i-99)%2]
 return 79+(i-191)//2,(7,11)[(i-191)%2]
assert len(slots)==87 and desc(206)[0]==86
def available(i,t,m):
 g,r=desc(i);same=int(targets[t]['unit'][1:])-1
 if m=='narrow':return (r==7 and g!=0 and g not in [8,9,10,11]and g<79)
 if m=='single':return r==7
 if m=='inside':
  if g<15:return g not in [8,9,10]
  if g<33:return (g-15)%9==same
  if g<70:return targets[t]['unit']==targets[g-33]['unit']
  if g<79:return g-70==same
  return True
 if m=='small':return g!=0 and r!=11 and g not in [8,9,10] and g<79
 if m=='global':return g>=15 and g<79
 if m=='joint':return True
 raise ValueError(m)
def solve(fn='plus'):
 per=np.fromfile(meta/(fn+'0.binary'),dtype='<f8').reshape(4,37,-1)
 h=per[:,:,0];g=per[:,:,1:208];H=per[:,:,208:].reshape(4,37,207,207)
 # Check the original statistics in the common space.
 if fn=='plus':
  ref=matrices('allmom0.binary')
  assert np.allclose(H[:,:,:99,:99],ref[2],atol=1.e-7)
  assert np.allclose(g[:,:,:99],ref[1],atol=1.e-7)
 conf=[('E2','joint',2),('E4','joint',4),('E8','joint',8),('E12','joint',12),('E16','joint',16),('E24','joint',24),
  ('N4','narrow',4),('N8','narrow',8),('D4','single',4),('D8','single',8),('D16','single',16),('S4','small',4),('S8','small',8),('I4','inside',4),('I8','inside',8),('I16','inside',16),('G4','global',4),('G8','global',8)]
 lines=[];raw=[]
 for fold in [0,1,2,3,9]:
  ok=np.arange(4)!=fold
  a=H[ok].sum(0);b=g[ok].sum(0);pop=h[ok].sum(0)
  for key,mode,n in conf:
   for role in range(37):
    U=a[role];prior=300
    reg=U+np.diag(.012*U.diagonal()+prior+.0006*pop[role])
    terms=select(b[role],reg,np.array([available(i,role,mode)for i in range(207)]),n,prior)
    lines.append(' '.join(map(str,[fold,key,role,len(terms),*[x for y in terms for x in y]])))
    for k,w in terms:
     i,r=desc(k)
     raw.append(dict(fold=fold,model=key,id=role,target=targets[role]['key'],feature=k,source=slots[i],exp=r,w=w))
 write(models/(fn+'.kernel'),'\n'.join(lines)+'\n');save(fn+'_design',raw)
if __name__=='__main__':solve()

