from basis18 import *
from actions18 import lattice0
def read_table(k):
 if k=='v':
  n=512;a=np.fromfile(work18/'V512.four','u1');b=a[:3072].view('<u2')
  z=(b&1023).astype(int);ex=np.zeros(n,int);ex[z]=b>>10
  X=split4(a[3072:].reshape(n,8))*(1<<ex)[:,None]
 elif k=='i':
  n=256;a=np.fromfile(work18/'I256_8.map','u1');z=a[:1536].astype(int)
  X=a[1536:].view('i1').reshape(-1,16).astype(float)*8
 assert set(z)==set(range(n))
 return z,X.astype(float)
def refine(k):
 rows=[]
 grad=np.fromfile(work18/(k+'.grad'),'<f8').reshape(2,1536,16)
 meta=tab18(k+'_tangent')
 assert len(meta)==77 and sum(int(x['active'])for x in meta)==89401447 and all(co[x['i']]['part']=='train'for x in meta)
 M,V,n=data();idx,X=read_table(k)
 S=8*V[:1536]
 R=collapse(S,idx,len(X))
 A=R+np.eye(16)*(.1*np.diagonal(R,axis1=1,axis2=2)+48./512**2)[:,None,:]
 project=scalar_project(8,-127,127)
 def form(M,T,X):
  if k=='i':
   c,y=project(M,T,X)
   return c,y
  return lattice0(M,T)
 for style in (0,1):
  g=collapse(grad[style],idx,len(X));a=np.linalg.solve(A,g[:,:,None])[:,:,0]
  print(k,style,'quantile',np.quantile(abs(a),[.5,.9,1]),flush=True)
  for step in [15,30,50,80]if style==0 else [30,50]:
   eta=step*.01
   c,y=form(A,np.einsum('nij,nj->ni',A,X)+eta*g,X)
   move=y-X;gain=(g*move).sum(1);cost=quad(A,move)*.5
   stay=eta*gain<cost
   y[stay]=X[stay]
   label=('V' if k=='v' else 'I256')+'R'+str(style)+'t'+str(step)
   if k=='v':
    v,e=compress(y,1);assert np.max(e)<=8
    dump(work18/(label+'.four'),(idx+(e[idx]<<10)).astype('<u2').tobytes()+v.tobytes())
    dump(work18/(label+'.exp'),y[idx].astype('<i2').tobytes())
   else:
    label+='_8'
    dump(work18/(label+'.map'),idx.astype('u1').tobytes()+(y/8).astype('i1').tobytes())
   q=y-X
   gain=float((g*q).sum()/np.log(2));cost=float(.5*quad(A,q).sum()/np.log(2))
   rows.append(dict(label=label,mode=style,step=step,edits=(q!=0).sum(),n=len(X),delta=int(np.max(abs(q))),linear=gain,penalty=cost,expected=gain-cost))
 save18(k+'_gradients',rows)
def test(k):
 b=base[k]+'+A'+k+'_100_256_12'
 inp=b.split('+')[1]
 return [b]+[b.replace(inp,x['label'])for x in tab18(k+'_gradients')]
if __name__=='__main__':
 if sys.argv[1]=='test':
  from analysis18 import score
  with (r18/'logs/gradtest').open('w')as f:subprocess.run([work18/'joint18','gradtest',*test('v'),*test('i')],stderr=f,check=True)
  score('gradtest')
 else:
  for k in sys.argv[1:]:refine(k)
