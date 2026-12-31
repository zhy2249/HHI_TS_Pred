from improve18 import *
def field(k,r):
 if r==1:return 'VR0t30' if k=='v'else 'I256R0t30_8'
 return f'VE{r}'if k=='v'else f'I256E{r}_8'
def key(k,r):
 return f'Q16r+{field(k,r)}+L4+M4+A{k}_100_256_12'
steps=[.30,.17,.15,.12,.10]
def makefit(k,r,mtrace):
 M,V,n=mtrace
 idx,X0=read_table(k);rows=[]
 R=collapse(8*V[:1536],idx,len(X0))
 A=R+np.eye(16)*(.1*np.diagonal(R,axis1=1,axis2=2)+48./512**2)[:,None,:]
 project=scalar_project(8,-127,127)
 X=X0.copy();carry=X.copy()
 for j in range(1,r+1):
  which=k if j==1 else k+str(j-1)
  meta=tab18(which+'_tangent')
  assert len(meta)==77 and sum(int(x['active'])for x in meta)==89401447 and all(co[x['i']]['part']=='train'for x in meta)
  grad=np.fromfile(work18/(which+'.grad'),'<f8').reshape(2,1536,16)
  g=collapse(grad[0],idx,len(X))
  eta=steps[j-1]
  carry+=eta*np.linalg.solve(A,g[:,:,None])[:,:,0]
  # quantization residues are accumulated in the continuous coordinates
  target=np.einsum('nij,nj->ni',A,carry)
  if k=='v':c,Y=lattice0(A,target)
  else:c,Y=project(A,target,X)
  penalty=quad(A,Y-carry);baseline=quad(A,X-carry)
  use=penalty<=baseline
  Y[~use]=X[~use]
  label=field(k,j)
  def persist(name,b):
   f=work18/(label+'.'+name)
   if f.is_file():assert f.read_bytes()==b,label
   else:dump(f,b)
  if k=='v':
   v,e=compress(Y,1)
   assert e.max()<=8
   persist('four',(idx+(e[idx]<<10)).astype('<u2').tobytes()+v.tobytes())
   persist('exp',Y[idx].astype('<i2').tobytes())
  else:
   persist('map',idx.astype('u1').tobytes()+(Y/8).astype('i1').tobytes())
  rows.append(dict(root=k,epoch=j,step=eta,source=which,train_bits=sum(float(v['cost'])for v in meta),change=np.count_nonzero(Y-X),drift=np.count_nonzero(Y-X0),peak=float(abs(Y).max()),target=label))
  X=Y.copy()
 save18(k+'_iterate',rows);print(rows[-1],flush=True)
def run(mode):
 meta=data()
 for j in range(1,len(steps)+1):
  for k in ['v','i']:
   suffix=k+str(j-1)
   if j>1 and not ((work18/(suffix+'.grad')).is_file() and (tb18/(suffix+'_tangent.csv')).is_file()):
    assert mode=='fit'
    subprocess.run([work18/'tangent18',suffix,key(k,j-1)],check=True)
   makefit(k,j,meta)
 if mode=='fit':
  from analysis18 import score
  with (r18/'logs/iterated').open('w')as f:
   subprocess.run([work18/'joint18','iterated']+[key(k,r)for k in ['v','i']for r in range(1,1+len(steps))],stderr=f,check=True)
  score('iterated')
if __name__=='__main__':run(sys.argv[1])
