"""Compare numerical Rice lengths with archived widths only. No bitstream input, entropy engine or label parsing."""
from base import *
import zipfile
V=P(os.environ['V']);AR=P(os.environ['AR']);R4=P(os.environ['R4'])
cols='c r fast slow first second span xEnd yEnd mask position mass occupied groupIndex'.split()
more='phase inter channel plane kind state x y step nz group edge signs qtdepth prediction mode skip merge affine axis hx hy maxX maxY reverse rate weight zero one truth'.split()
dt=np.dtype([(k,'<u2')for k in cols]+[(k,'u1')for k in more])
loc={k:(f.with_suffix('').with_suffix('.zip'),v[0])for f in sorted(AR.glob('E104_features-0*.files.json')) for k,v in js(f).items()if k.endswith('.events')}
sources={(int(t['i']),int(t['fr'])):t for t in read(V/'data/events.csv')}
def event(i,k,fr):
 tag=f'trace/{k}/{fr}.events';f,h=loc[tag]
 with zipfile.ZipFile(f)as z:b=z.read(tag)
 assert js(R4/'trace'/k/'receipt.json')['files'][f'{fr}.events']==hashlib.sha256(b).hexdigest()==h
 if (i,fr)in sources:assert sources[i,fr]['sha']==h
 return np.frombuffer(b,dt)
def test(i):
 m=point(i);k=m['case'];n=int(next(v['i']for v in read(V/'data/cases.csv')if v['case']==k))
 tu,ac=old(i);mapping=np.load(data/f'map{i}.npy');tally=0
 E=np.load(cache/f'ep{i}.npy');grp=tu[:,0][E[:,0]]
 stats=[];rec=[]
 counts=np.repeat(np.arange(len(tu)),tu[:,11])
 signs1=np.bincount(counts,((ac[:,0]//16)==1).astype(int),minlength=len(tu)).astype(int)
 # Both dimensions of the sign area are >=8 on a 16+ axis absent NST in the tested configs.
 def extra(t):
  h=tu[t];w,b=h[1:3];axis=b if b>=8 else w
  return int(signs1[t]>0) if h[8] or axis<16 else 0
 for fr in range(32):
  z=event(n,k,fr);U=(z['phase']==8)&(z['plane']==1)
  reg=U&(z['position']>0)
  cg=U&np.isin(z['c'],[175,176,833,834]);allz=z['c']==65534
  mark=reg&(z['edge']==2)&(z['kind']==1)
  id0=mark.cumsum()+tally-1;tally+=int(sum(mark))
  wc=(reg|cg)&np.isin(id0,mapping)
  col=np.where(wc)[0];b=z[col]
  targets=np.flatnonzero(grp==fr)
  if not len(targets):continue
  # Determine the numerical record immediately before each remainder. Any EP signs follow the full group.
  last={};signoff={}
  ixG=id0[col]*1024+b['groupIndex'].astype(int)-1
  cut=np.flatnonzero(np.r_[np.diff(ixG)!=0,True])
  for g,j in zip(ixG[cut],col[cut]):last[g]=int(j)
  nxt={}
  for ei in targets:
   t,pos,flag,mag,s,rice,rem,L,_,_=map(int,E[ei]);g=mapping[t]*1024+pos//16
   if g not in nxt:
    if g not in last:
     # No regular decision or group flag in DC group. Mark separately, no guess of sign position.
     assert pos//16==0
     q1=g+1
     if q1 in nxt and nxt[q1]>=0:nxt[g]=nxt[q1]+extra(t)
     elif q1 in last and q1 not in nxt:
      j=last[q1];nxt[g]=j+1+int(z[j]['kind']==7 and z[j]['truth']==1)+extra(t)
     else:nxt[g]=-1
    else:
     j=last[g];nxt[g]=j+1+int(z[j]['kind']==7 and z[j]['truth']==1)
   a=nxt[g]
   if a<0:rec.append((ei,-1,-1,-1));continue
   # Number of unary observations, followed by at most one grouped suffix observation.
   q=rem>>rice;d=max(0,q-4).bit_length()-1 if q>=5 else 0
   cut0=q+1 if q<5 else min(17,6+d)
   suffix=L-cut0
   b0=a+cut0+(suffix>0)
   valid=bool(b0<=len(z) and np.all(allz[a:b0])and np.all(z['step'][a:a+cut0]==1)and (not suffix or z['step'][b0-1]==suffix))
   if not valid:
    if len(stats)<3:stats.append((ei,t,pos,flag,rice,rem,L,z['step'][a:b0].tolist(),z['c'][a:b0].tolist()))
    rec.append((ei,0,0,0));nxt[g]=-1
   else:
    rec.append((ei,1,cut0,suffix));nxt[g]=b0
 y=np.array(rec)
 assert np.array_equal(y[:,0],np.arange(len(E)))
 np.savez_compressed(data/f'width{i}.npz',width=y[:,1:].astype('i2'))
 print('point',i,len(E),int(sum(y[:,1]==1)),int(sum(y[:,1]==0)),str(stats[:1])[:136],flush=True)
 return dict(i=i,events=len(E),checked=int(sum(y[:,1]==1)),mismatch=int(sum(y[:,1]==0)),uncertain=int(sum(y[:,1]<0)))
if __name__=='__main__':
 import sys
 if len(sys.argv)>1:test(6)
 else:
  with ProcessPoolExecutor(3)as w:write('ledger',list(w.map(test,groups()['LB21'])),data)
