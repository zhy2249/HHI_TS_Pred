from sparse13 import *
from lloyd13 import cluster
def reduce13():
 d,B,g,H,n,t=problem();p=np.load(work13/'pool.npz')
 # The fitting normal equations use just these 15 columns. All support cross terms kept.
 j=np.array([*range(8),12,*range(40,46)],int)
 f=work13/'sufficient.npz'
 with f.open('wb')as s:
  np.savez_compressed(s,cols=j,local_g=g[:,j],local_h=H[:,j[:,None],j],local_n=n,task=t,shared_g=p['g'][:,j],shared_h=p['H'][:,j[:,None],j])
  s.flush();os.fsync(s.fileno())
 print(sha(f),f.stat().st_size)
def restore():
 z=np.load(work13/'sufficient.npz');g=z['local_g'];h=z['local_h'];t=z['task']
 assert (z['cols']==[*range(8),12,*range(40,46)]).all()and z['local_n'].sum()==82027481
 frozen=json.loads((pub13/'frozen.json').read_text())['files']
 for key in [3,13]:
  v=project(z['shared_g'],z['shared_h'],list(range(8,15)),4.,.15)if key==13 else np.zeros((37,15))
  v=np.clip(np.rint(v*4096),-32767,32767)/4096.
  r=g-np.einsum('ijk,ik->ij',h,v[t]);label,q=cluster(h,r,256)
  assert np.all(label[t<0]==0)and not q[0].any()
  out=((v[:,8:]*4096).astype('<i2').tobytes()if key==13 else b'')+label.tobytes()+q.tobytes()
  dst=work13/f'atom{key}.dat'
  assert hashlib.sha256(out).hexdigest()==frozen[str(dst.relative_to(root))]
  if dst.exists():assert dst.read_bytes()==out
  else:
   with dst.open('wb')as f:f.write(out);f.flush();os.fsync(f.fileno())
  print(key,len(out),sha(dst))
if __name__=='__main__':
 if 'extract'in sys.argv:reduce13()
 restore()
