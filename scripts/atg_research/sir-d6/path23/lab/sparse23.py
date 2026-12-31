from basis23 import *
def solveaxis(H,v,axes):
 terms=np.array(sorted(set(x%32 for x in axes))+[x+32 for x in axes],dtype=int)
 gain,vals=subproblem(H,v,terms)
 return gain,terms,vals
def assign(F,uniform=True,cap=16,cheap=False):
 out=np.zeros((47,96));masks=[]
 for t in range(47):
  v=.85*F['grad'][t]+.15*F['teach'][t]
  H=F['H'][t].copy()
  H+=np.diag(np.repeat([190.,15.,140.],32)+.004*H.diagonal())
  opts=list(range(64)) if not cheap else [x for x in range(64) if x%32<8 or x%32>=16]
  active=[]
  for n in range(cap):
   avail=[a for a in opts if a not in active and (not uniform or sum(k//32==a//32 for k in active)<cap//2)]
   def test(x):return solveaxis(H,v,active+[x])[0]
   active.append(max(avail,key=test))
  # Swap a pair only when its refitted regularized cost decreases
  for repeat in range(2):
   changed=False
   for n in range(cap):
    old=active.pop(0);test0=test(old)
    avail=[a for a in opts if a not in active and (not uniform or a//32==old//32)]
    step=max(avail,key=test)
    if test(step)<=test0+1.e-6:step=old
    active.append(step);changed|=step!=old
   if not changed:break
  active.sort();gain,u,w=solveaxis(H,v,active);out[t,u]=w
  masks.append(active)
  if t%8==0:print(cap,uniform,cheap,t,len(set(k%32 for k in active)),flush=True)
 return np.array(masks),out
def bias(F,axes):
 d=np.zeros(384);z=np.zeros((47,96))
 for i in range(7):
  for t,u in enumerate(axes):
   H=F['H'][t].copy()
   H+=np.diag(np.repeat([190.,15.,140.],32)+.004*H.diagonal())
   _,ix,w=solveaxis(H,.85*F['grad'][t]+.15*F['teach'][t]-F['A'][t].T@d,u)
   z[t,ix]=w
  if i==6:break
  d=((.85*F['bias']+.15*F['teacher']).sum(0)-np.einsum('tki,ti->k',F['A'],z))/(250+F['mass'].sum(0))
 return z,d
def run(names):
 a,b=readm('train'),readm('select')
 for name in names:
  cap=8 if name=='eight'else 16
  axes,z=assign(a,name!='variable',cap,name=='cheap')
  r,d=bias(a,axes)
  vals=[];wgt=[]
  for j,(q,e) in enumerate([(z,np.zeros(384)),(r,d)]):
   vals.append(dict(design=name,cap=cap,fixed=1,bias=j,train=value(a,q,e),select=value(b,q,e)))
   wgt.extend([*q.flatten(),*e])
  print(vals,flush=True)
  save23('search_'+name,vals)
  save23('axes_'+name,[dict(task=i,fast=sum(u<32),distinct=len(set(u%32)),both=len(u)-len(set(u%32)),atoms=' '.join(str(v)for v in u))for i,u in enumerate(axes)])
  for path,arr in [(name+'.u8',axes.astype('u1')),(name+'.state',np.array(wgt,'<f4'))]:
   with (work23/path).open('wb')as f:f.write(arr.tobytes());f.flush();os.fsync(f.fileno())
if __name__=='__main__':run(sys.argv[1:])
