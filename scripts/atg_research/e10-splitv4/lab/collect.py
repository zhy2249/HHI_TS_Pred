from scope import *
import numpy as np
def take(k,cpu):
 t=bvi[k]if k in bvi else cases[k]
 a=traces/k;src=Path(t['file']);sig=sha(src);app=root/'bin/Observer'
 old=n/'traces'/k;prev=rd(old/'ok.json')
 assert prev['trial']['src']==sig==t['sha256'] and prev['digest']==sha(old/'n1.dat')
 assert sha(t['log'])==(inputs[k,]['log']if k in bvi else cat[k]['log'])
 tag=dict(case=k,source=sig,old=prev['digest'],program=exe,role=role(k))
 mark=a/'ok.json';raw=a/'n1.dat';dst=a/'split.dat'
 if mark.exists():
  q=rd(mark);assert q['id']==tag and sha(dst)==q['digest'] and sha(a/'read.log')==q['log']
  return q['row']
 u=run([app,'-b',src,'--SEIDecodedPictureHash=1'],a,'read',cpu)
 assert re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',(a/'read.log').read_text())==t['md5']
 b=np.memmap(raw,dtype='uint8',mode='r').reshape(-1,228)
 x=np.memmap(old/'n1.dat',dtype='uint8',mode='r').reshape(-1,132)
 assert len(x)==len(b) and np.array_equal(b[:,:132],x),(k,len(b),len(x))
 sel=np.flatnonzero(b[:,4]<10)
 n0=len(sel)
 if k in bvi and n0>8192:
  seed=int.from_bytes(hashlib.sha256((k+'-N1v3-0').encode()).digest()[:8],'little')
  sel=np.sort(np.random.default_rng(seed).choice(sel,8192,replace=False))
 # For training keep only the sampled SplitFlag positions; test data retains every N1 event.
 if k in bvi:b[sel,:].tofile(dst)
 else:os.replace(raw,dst)
 obs=b[sel];assert np.all(obs[:,4]<10)and np.all(obs[:,1]<=1)
 assert np.all(obs[:,224]==(obs[:,2]&1)) and np.any(obs[:,164:196])
 q=dict(case=k,seq=t['seq'],cfg=t['config'],role=role(k),frames=int(t['frames']),qp=t['qp'],total=len(b),split=n0,kept=len(sel),ref_available=int(np.count_nonzero(obs[:,0]&8)),history=int(np.count_nonzero(obs[:,164])),residual=int(np.count_nonzero(obs[:,132]|obs[:,144])),trace=sha(dst),source=sig,binary=exe,peak=u['kib'])
 put(mark,dict(id=tag,digest=q['trace'],row=q,log=sha(a/'read.log'),**u))
 if k in bvi:raw.unlink()
 return q
if __name__=='__main__':
 resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 inputs=ix(rows(v3/'tables/bvi_sources.csv'),'case');exe=sha(root/'bin/Observer')
 assert all(inputs[k,]['stream']==bvi[k]['sha256']for k in bvi)
 write(tables/'bvi_sources.csv',list(inputs.values()))
 for label,keys in [('samples',sorted(bvi,key=lambda k:(role(k)=='dev',k))),('test_trace',list(cat))]:
  def lane(j):
   out=[]
   for a,k in enumerate(keys[j::4]):
    out.append(take(k,2*j))
    if not a%6:log(label,j,a,k)
   return out
  with cf.ThreadPoolExecutor(4)as pool:args=sum(pool.map(lane,range(4)),[])
  args.sort(key=lambda r:keys.index(r['case']))
  write(tables/(label+'.csv'),args);log(label,len(args),sum(q['split']for q in args),sum(q['kept']for q in args))

