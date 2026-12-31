from env5 import *
import numpy as np
app=bin0/'Observer';exe=sha(app);D=len(read('fields'))+1
prior=ix(rows(v4/'tables/samples.csv')+rows(v4/'tables/test_trace.csv'),'case')
def collect(k,cpu):
 a=traces/k;r=origin(k);src0=Path(r['file']);f=a/'n1v5.dat';ok=a/'ok.json'
 assert r['sha256']==sha(src0)==prior[k,]['source']
 if ok.exists():
  q=rd(ok);assert q['binary']==exe and q['trace']==sha(f)and q['log']==sha(a/'read.log')
  return q
 u=run([app,'-b',src0,'--SEIDecodedPictureHash=1'],a,'read',cpu)
 assert re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',(a/'read.log').read_text())==r['md5']
 other=p/'e10-n1/traces'/k
 assert sha(other/'n1.dat')==rd(other/'ok.json')['digest']
 x=np.memmap(other/'n1.dat',mode='r',dtype='u1').reshape(-1,132)
 y=np.memmap(f,mode='r',dtype='<u2').reshape(-1,D)
 assert len(y)==len(x) and len(y)==int(prior[k,]['total'])
 assert np.array_equal(y[:,0],x[:,1])and np.array_equal(y[:,1],x[:,4])and np.array_equal(y[:,2],x[:,2]+256*x[:,3].astype("u2")),k
 n0=int(np.count_nonzero(y[:,1]<10));assert n0==int(prior[k,]['split'])
 res=dict(case=k,cfg=r['config'],role=role(k),frames=int(r['frames']),qp=int(r['qp']),total=len(y),split=n0,type=len(y)-n0,source=sha(src0),trace=sha(f),log=sha(a/'read.log'),binary=exe,match='y,c,r',peak_KiB=u['kib'])
 put(ok,res);return res
if __name__=='__main__':
 resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 def worker(i):
  a=[]
  for j,k in enumerate((ids+ev)[i::4]):
   a.append(collect(k,4+2*i))
   if j%7==0:log(i,j,k)
  return a
 with cf.ThreadPoolExecutor(4)as pool:ar=sum(pool.map(worker,range(4)),[])
 ar.sort(key=lambda q:(ids+ev).index(q['case']))
 write(tables/'capture.csv',ar);log('pass',len(ar),sum(z['total']for z in ar))
