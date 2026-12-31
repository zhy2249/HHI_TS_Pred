from init import *
from axes import loadP
from concurrent.futures import ProcessPoolExecutor
def stored(i):
 z=P(os.environ['Z']);t=source()[i]
 ref=next(q for q in read(z/'data/cases.csv')if q['case']==t['case'])
 assert ref['stream_sha']==t['sha256'] and ref['whole_bits']==t['bits']
 with np.load(z/('data/v'+ref['i']+'.npz'))as f:tu=f['tu'];ac=f['ac']
 v=loadL(i,'m fr edge span position state');d=loadP(i)
 starts=np.flatnonzero(v['edge']==2);ends=np.r_[starts[1:],len(v['m'])];length=ends-starts
 key=list(zip(v['fr'][starts],v['span'][starts],d['maxX'],d['maxY']))
 cc=0;matches=0;nz=0;count=0;events=0;total=0;same=0;miss=0
 at=0;failed=0;gg={4:3,8:5,16:7,32:9};index={}
 for j,q in enumerate(key):index.setdefault(tuple(map(int,q)),[]).append(j)
 from bisect import bisect_left
 for t in tu:
  fr,w,h,l=t[:4];k=t[-1];x=ac[cc:cc+k].astype('i4');cc+=k
  q=(fr,l+1,gg[w],gg[h]);s=index.get(q,[])
  pos=x[:,0];m=(x[:,1]+1)//2
  word=np.zeros(l+1,'u1');word[pos]=np.minimum(m,8)
  for z in range(bisect_left(s,at),len(s)):
   t0=s[z];r0=slice(starts[t0],ends[t0])
   r=v['position'][r0]-1
   if not np.array_equal(v['m'][r0],word[r]):continue
   mask=pos>=r[-1]
   if mask.sum()!=np.count_nonzero(v['m'][r0]):continue
   if not np.array_equal(x[mask,2],v['state'][r0][v['m'][r0]>0]):continue
   count+=1;at=t0+1;events+=len(r);nz+=mask.sum();break
  else:failed+=1
 assert cc==len(ac)
 print(i,len(tu),len(starts),count,failed,flush=True)
 return dict(i=i,all=len(starts),tu=len(tu),matched=count,failed=failed,positions=events,nonzero=nz,origin=ref['data_sha'],ac=ref['slope_sha'],stream=ref['stream_sha'])
if __name__=='__main__':
 z=P(os.environ['Z']);assert sha(z/'TQ10-materials.zip')=='7ad007577e1d75e0184c6cbc743ff7f347153c336c10f0be178be814e36a16a3'
 codes=[x['case']for x in read(z/'data/cases.csv')]
 with ProcessPoolExecutor(4)as ex:write('alignment',list(ex.map(stored,[q for q,t in enumerate(source())if t['case']in codes])),data)
