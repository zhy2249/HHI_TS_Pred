from thirteen import *
import numpy as np,math
D=48
def packets(part):
 x=tab13('cap_'+part);ref={v['i']:v for v in tab13('probe_'+part)}
 assert len(ref)==len(x)
 for v in x:
  i=v['i'];assert v['digest']==ref[i]['digest']and v['n']==co[i]['regular']and co[i]['part']==part
  a=np.fromfile(work13/(i+'.mom'),dtype=np.float64).reshape(37,D+D*D+1)
  h=a[:,D:-1].reshape(-1,D,D);h=h+np.tril(h,-1).transpose(0,2,1)
  assert a[:,-1].sum()==int(v['n'])and np.isfinite(a).all()
  yield i,a[:,:D],h,a[:,-1]
def source():
 g=np.zeros((37,D));h=np.zeros((37,D,D));n=np.zeros(37)
 for i,a,b,z in packets('train'):g+=a;h+=b;n+=z
 return g,h,n
def dictionary():
 base=list(range(12))+[12];f0=[8,9,10,11,12];f1=base+[13,14,15]
 s=[24+i for i in range(8)];m=[32+i for i in range(8)];l=[40+i for i in range(8)]
 return dict(zero=[],begin=[12],read=f0,initial=f1,anchor=[12,40,41,42,43,44,45,46,47],latency=f0+l,slow=base+l,core=f1+l,twice=base+s+l,duo=base+m+l,thrice=base+s+m+l,wave=f1+s+m+l,nonlinear=list(range(D)))
def build(g,H):
 desc=[];w=[]
 for name,q in dictionary().items():
  ix=np.array(q,dtype=int)
  for reg in [.015,.15]:
   M=H[:,ix[:,None],ix]
   R=M+np.eye(len(q))*(4.+reg*np.diagonal(M,axis1=1,axis2=2))[:,None,:]
   a=np.zeros_like(g)
   if q:a[:,ix]=np.linalg.solve(R,g[:,ix,None])[...,0]
   desc.append(dict(id=len(desc),name=name,reg=reg,k=len(q)));w.append(a)
 return desc,np.stack(w)
def study():
 g,H,n=source();desc,w=build(g,H);out=[]
 for i,a,b,t in packets('select'):
  v=co[i];z=100/(math.log(2)*int(v['bits']))
  num=np.einsum('ktj,tj->k',w,a)*z;den=np.einsum('ktj,tjl,ktl->k',w,b,w)*z
  for k,d in enumerate(desc):out.append(dict(i=i,cfg=v['cfg'],seq=v['seq'],qp=v['qp'],**d,num=num[k],den=den[k],gain=num[k]-.5*den[k]))
 rows=report(out,['num','den','gain'],list(desc[0]))
 save13('phase_points',out);save13('phase',rows)
 with (work13/'pool.npz').open('wb')as f:np.savez_compressed(f,g=g,H=H,n=n);f.flush();os.fsync(f.fileno())
 with (work13/'pool.weights').open('wb')as f:w.astype('f').tofile(f);f.flush();os.fsync(f.fileno())
 for k,v in by(rows,lambda r:r['id']).items():
  if k%2 or k==24:print(k,v[0]['name'],*[round(z['gain'],6)for z in v])
 print('role switches',sum(int(x['role_changed'])for t in ['train','select']for x in tab13('cap_'+t)))
if __name__=='__main__':study()

