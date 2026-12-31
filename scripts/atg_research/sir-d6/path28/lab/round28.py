from twentyeight import *
import numpy as np,math
def unpack(f):
 v=np.fromfile(f,'<f4').reshape(384,120).astype(float)
 return np.concatenate([v[:,:16],v[:,112:120]],axis=1),v[:,16:112].reshape(-1,3,2,16)
def integer(m,kind='byte',s=1):
 W,V=[q.copy()for q in m];s=np.asarray(s)
 V[:,1:]*=s;W[:,:16]/=s
 wide=kind=='wide'
 scale=4 if wide else 1
 w=np.rint(W*scale*64/math.log(2))
 q=np.rint(V[:,0]*256).clip(0,255)
 d=np.rint(V[:,1]*(512 if wide else 32))
 v=np.rint(V[:,2]*64)
 def count(x):return int((abs(x)>127).sum())
 r=dict(read=count(w),bias=count(d),slope=count(v))
 if not wide:w=w.clip(-127,127);d=d.clip(-128,127)
 yr=np.concatenate([q,d*(1 if wide else 16),v.clip(-127,127)],axis=2).reshape(len(V),-1)
 return np.hstack((w,yr)).astype('<i2'),r
def dump(tag,plans,weights):
 z=np.stack(weights).astype('<i2')
 assert z.shape==(len(plans),384,120)
 with (work28/(tag+'.i16')).open('wb')as f:
  f.write(z.tobytes());f.flush();os.fsync(f.fileno())
 save28(tag+'_plan',plans)
def generate():
 plans=[];params=[]
 for name,drive in [('plain',0),('power',1),('base',2)]:
  for epoch in [1,3,4]:
   net=unpack(work28/f'{name}_{epoch}.nn')
   for kind in ['byte','wide']:
    for s in ([1,.75,1.25]if epoch==4 and kind=='byte'else [1]):
     v,r=integer(net,kind,s)
     plans.append(dict(id=len(params),name=name,epoch=epoch,ar=drive,scale=4 if kind=='wide'else 1,gauge=s,**r));params.append(v)
 dump('round',plans,params)
def review(tag='round',save=True):
 plan=tab28(tag+'_plan');pool={v['id']:v for v in plan}
 a=tab28(tag);base={(r['i'],r['id']):r for r in tab28('pilot')if r['coarse']=='0'}
 orig={u['i']:u for u in tab25('loop')if u['model']=='-1'}
 rows=[]
 for q in a:
  i=q['i'];m=co[i];assert m['part']=='select'
  z=pool[q['id']];assert z['ar']==q['ar']
  loss=lambda l,k='payload':100*(float(l[k])-float(q[k]))/int(m['bits'])
  w=base[i,'-3']
  rows.append(dict(i=i,seq=m['seq'],cfg=m['cfg'],qp=m['qp'],id=q['id'],coarse=q['coarse'],gain=loss(w),nominal=loss(w,'cost'),first=loss(w,'first'),later=loss(w,'cost')-loss(w,'first'),vs567=loss(base[i,'-2']),vs24=loss(orig[i])))
 y=report(rows,'gain nominal first later vs567 vs24'.split(),['id','coarse'])
 for k,v in [(tag+'_points',rows),(tag+'_roll',y)]:
  if save:save28(k,v)
  else:assert tab28(k)==[{a:str(b)for a,b in z.items()}for z in v]
 if save:
  for (k,m),z in by(y,lambda a:(a['id'],a['coarse'])).items():
   if m=='1'and z:print(k,m,*[round(u['gain'],5)for u in z])
 return y
if __name__=='__main__':
 if len(sys.argv)==1:generate()
 else:review(sys.argv[1])
