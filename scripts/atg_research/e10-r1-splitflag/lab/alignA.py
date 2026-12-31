from capture import *
def sample(n,seed):
 ar=np.arange(min(n,32768));x=seed+833
 for j in range(32768,n):
  x=(x^(x<<13))&0xffffffff;x^=x>>17;x=(x^(x<<5))&0xffffffff
  t=(x*(j+1))>>32
  if t<32768:ar[t]=j
 return ar
def finish():
 b=rd(E/'metadata/bvi.json');qs=get('bvi')
 work=root/'work';paths=work/'bvi_aligned.bin'
 if not paths.exists():shutil.copyfile(work/'bvi.bin',paths)
 points=np.memmap(paths,dtype='u1',mode='r+').reshape(-1,86)
 parts=np.cumsum([0]+[int(q['used'])for q in qs])
 v0=[int(q['ordinal'])for q in qs if q['abc']=='0']
 def one(j,core):
  r=qs[j];k=r['case'];q=b[k];path=work/'bvi'/k;f=Path(q['file']);done=path/'audit.json'
  x0=points[parts[j]:parts[j+1]]
  if done.exists():
   rec=rd(done);assert rec['subset']==hashlib.sha256(x0.tobytes()).hexdigest();return rec
  assert sha(f)==r['stream']==q['sha256'] and list(b)[j]==k
  rr=run([ob,'-b',f,'--SEIDecodedPictureHash=1'],path,'decode',core)
  assert re.findall(r'\[MD5:([\w,]+),\(OK\)\]',(path/'decode.log').read_text())==q['md5']
  m=np.fromfile(path/'sf.dat','u1').reshape(-1,82);assert len(m)==int(r['raw'])
  h=np.memmap(path/'banks.dat',mode='r',dtype='<u2').reshape(-1,7)
  z=h[(h[:,0]&2047)<10];del h
  assert len(z)==len(m)
  addr=sample(len(m),j+2307901)
  b0=m[addr];assert np.array_equal(b0[:,20:],x0[:,24:]),k
  assert np.array_equal(z[addr,1]+512*(z[addr,0]>>11),x0[:,0]+256*x0[:,1].astype('u2'))
  av=m[m[:,0]<64];pre=np.fromfile(E/'packed/1'/k/'0.dat','u1').reshape(-1,22)
  assert np.array_equal(pre[:,2:],av[sample(len(av),j+2307901),:20]),k
  x0[:,4:24]=b0[:,:20];x0[:,3]|=4+(b0[:,0]<64).astype('u1')
  points.flush()
  rec=dict(case=k,cfg=r['cfg'],frames=q['frames'],source=sha(f),rows=len(m),matched=len(addr),a_match=len(pre),subset=hashlib.sha256(x0.tobytes()).hexdigest(),observer=sha(ob),status=rr['status'],kib=rr['kib'])
  put(done,rec)
  for name in ('banks.dat','sf.dat'):(path/name).unlink()
  log('aligned',k,rec['kib']);return rec
 def lane(i):return [one(j,i*2)for j in v0[i::2]]
 with cf.ThreadPoolExecutor(2)as th:recs=sum(th.map(lane,range(2)),[])
 write(tables/'bvi_alignment.csv',recs)
 assert np.all(points[:,3]&4)
 put(meta/'all.hash',sha(paths)+'\n')
if __name__=='__main__':finish()
