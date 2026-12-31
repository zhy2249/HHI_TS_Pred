from policy import *
from selection import choose,save_model
from axes import loadP
def side(i,b):
 t=np.load(data/f'H{i}.npz');P0=t['col'].astype('i4');flags=t['mask'].astype('i4')
 x,y,c,r,n,last,count=P0.T
 if b=='A':
  q=loadP(i);a=q['which'];Y=q['axis']==2;pos=q['t']
  co=np.where(Y,y[a],x[a]);sec=np.where(Y,x[a],y[a])
  feat={'cx':x[a],'cy':y[a],'ctot':x[a]+y[a],'caxis':co,'cother':sec,'cc':n[a],'cpeak':np.maximum(c[a],r[a]),'cpair':np.minimum(c[a],r[a]),'crel':np.where(n[a]>0,25+co-2*pos,0).clip(0)}
  active=n[a]>0
 else:
  d=loadL(i,'m edge n groupIndex');id0=(d['edge']==2).cumsum()-1;curr=d['groupIndex'].astype('i4')
  L=np.maximum(last-2,0);lo=np.cumsum(L)-L
  left=(curr-2).clip(0,L[id0])
  end=lo[id0]+L[id0]
  arr=np.r_[0,np.cumsum(flags)]
  N=arr[end]-arr[end-left]
  # "next" excludes the inferred/unknown DC group. The empty tag never reads a non-existing entry.
  nxt=np.where(left>0,np.r_[flags,0][np.maximum(end-left,0)],0)
  upper=L[id0]-left-(curr<last[id0])*(curr>1)
  seen=np.maximum(0,upper)
  pre=arr[lo[id0]+seen]-arr[lo[id0]]
  feat={'total':count[id0],'density':(count[id0]*16)//L[id0].clip(1),'empty':(L-count)[id0],
    'following':N,'gapBeyond':left-N,'neighbors':nxt,'fillBeyond':N*16//left.clip(1),'where':curr,'left':left,'prevSeen':pre,'prevFree':seen-pre,
    'progress':16*(last[id0]-curr)//last[id0].clip(1),'flag':(count[id0]>0).astype(int)}
  active=left>0
  if b=='S':sel=d['edge']==0
  if b=='M':sel=d['m']>0
  if b=='G':
   nn=d['n'].astype('i4');idx=np.repeat(np.arange(len(nn)),nn)
   kind=np.arange(len(idx))-(np.cumsum(nn)-nn)[idx]+(d['edge'][idx]>0)
   sel=idx[kind>=2]
  feat={k:v[sel]for k,v in feat.items()};active=active[sel]
 return {k:v.clip(0,63).astype('u1')for k,v in feat.items()},active
def readfeatures(i,b):
 cached=i<20
 f,y,r=bank(i,b,cached)
 a,hit=side(i,b)
 assert len(hit)==len(y)
 f.update(a)
 return f,y,r,hit
def fit(b,prior=False):
 blocks=[];nt=[8,4,6,4][TYPES.index(b)]
 for i in ids('learn'):
  f,y,r,hit=readfeatures(i,b)
  if b=='A':new='cx cy ctot caxis cother cc cpeak cpair crel'.split()
  else:new='total density empty following gapBeyond neighbors fillBeyond where left prevSeen prevFree progress flag'.split()
  if prior:new=[] if b=='A'else 'where prevSeen prevFree progress'.split()
  keys=sorted(set(f).intersection(choose(b,'narrow'))|set(new))
  ix=np.random.default_rng(401+i).choice(len(y),min(len(y),45000),replace=False)
  blocks.append((np.stack([f[n][ix]for n in keys]),y[ix],r[ix]))
 x,y,r=[np.ascontiguousarray(np.concatenate(k,axis=-1))for k in zip(*blocks)]
 rules=np.empty((nt,7,2),'i4');v=np.empty((nt,128),'i4')
 lib.generate(len(y),len(x),64,nt,7,.5,5,*[a.ctypes.data for a in (x,y,r,rules,v)])
 print(b,'added',[(keys[i],int(h))for i,h in rules.reshape(-1,2)if keys[i]in new],flush=True)
 t=[dict(tests=[[keys[k],int(s)]for k,s in row],d=v[j].astype(int).tolist())for j,row in enumerate(rules)]
 (data/((('Visible' if prior else 'Early')+b+'.json'))).write_text(json.dumps(t,separators=(',',':'))+'\n')
def active(job):
 from evaluate import predict_serial,base
 i,b=job;B=int(source()[i]['bits']);k=models['R4'][TYPES.index(b)]
 f,y,r,hit=readfeatures(i,b);new=predict_serial(f,r,b,k,'Early');original=predict_serial(f,r,b,k,'Visible')
 d=(base(original,y,b)-base(new,y,b))*100/B
 return dict(i=i,part=b,n=len(d),affected=int(sum(hit)),whenActive=d[hit].sum(),off=d[~hit].sum(),diff=d.sum(),gross=(base(r,y,b)-base(new,y,b)).sum()*100/B)
if __name__=='__main__':
 with ProcessPoolExecutor(4)as ex:list(ex.map(fit,TYPES,[True]*4))
 with ProcessPoolExecutor(3)as ex:res=list(ex.map(active,it.product(range(40),TYPES)))
 write('visible',res)
 for tag,ii in groups().items():
  print(tag,[(b,round(sum(a['diff']for a in res if a['part']==b and a['i']in ii)/len(ii),5))for b in TYPES])
