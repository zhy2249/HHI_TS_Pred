from correct27 import *
def inputs(K,save=False):
 idx,r0,r1={16:(4,3,4),32:(6,16,17)}[K]
 d=np.load(work27/'joint.npz')
 table,cls,keys,X=[d[f'{idx}_{j}'].astype(int)for j in range(4)]
 addr=cls[:,None]*64+keys
 assert len(table)==K and np.array_equal(table[cls[:,None],keys][:,:,1:],X[:,:,1:])
 base=old()[1]
 assert np.array_equal(X[:,:,0],base[:,:,0])
 trial=np.fromfile(work27/'trust.i16','<i2').reshape(-1,384,16,5).astype(int)
 read=trial[[r0,r1],:,:,0]-base[:,:,0]
 steps=delta(X,base)
 if save:
  with (work27/f'codes{K}.blob').open('wb')as f:
   f.write(addr.astype('<i4').tobytes());f.write(steps.astype('<f4').tobytes());f.write(read.astype('<f4').tobytes())
   f.flush();os.fsync(f.fileno())
 return addr,steps,read,table,cls,keys
def build(K,stride):
 inputs(K,True)
 width=K*64+3
 W=np.zeros((width,width))
 process=subprocess.Popen([work27/'system27',str(K),str(stride)],stdout=subprocess.PIPE)
 samples=0
 for step in iter(lambda:process.stdout.read(1024*width*4),b''):
  x=np.frombuffer(step,'<f4').reshape(-1,width)
  W+=x.T@x
  samples+=len(x)
  if samples%32768==0:print(K,samples,flush=True)
 assert process.wait()==0
 stats=tab27(f'system{K}')
 ref={r['i']:r for r in tab27('train_mark')}
 assert len(stats)==77 and all(a['digest']==ref[a['i']]['digest']for a in stats) and sum(int(a['samples'])for a in stats)==samples
 assert np.max(abs(W-W.T))<1.e-7 and np.isfinite(W).all()
 with (work27/f'coupled{K}.f64').open('wb')as f:
  f.write(W.astype('<f8').tobytes());f.flush();os.fsync(f.fileno())
 print('verified',K,samples,W.diagonal()[-3:],flush=True)
if __name__=='__main__':
 for k in sys.argv[1:]:build(int(k),320 if int(k)==16 else 640)
