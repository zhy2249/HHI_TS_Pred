from core import *
from pack import payload,count,signal
from emit import name
cohort=sys.argv[1]if __name__=='__main__'else'bvi'
inputs=rd(meta/'inputs.json');catalog=rows(meta/'catalog.csv');lookup={v['case']:v for v in catalog}
def reprice(k,zone,source=None,fp=None,aux=None,binary=None):
 base=root/zone;key=inputs[k]if source is None else source
 trial=base/'replay'/k;trial.mkdir(exist_ok=True,parents=True)
 app=binary or base/'replay_n1'
 archive=root.parent/'e10-st2/traces'/k
 f=fp or archive/'events.dat';stats=rd(archive/'ok.json')if not fp else None
 data=aux or root/'traces'/k/'n1.dat'
 if not fp:assert sha(f)==stats['digest']and stats['trial']['src']==key['sha256']and sha(data)==rd(data.parent/'ok.json')['digest']
 stream=Path(key['file']);assert sha(stream)==key['sha256']
 baseByte=stream.read_bytes();ref=count(baseByte)
 plan={'binary':sha(app),'source':key['sha256'],'events':sha(f),'trace':sha(data)}
 costs=trial/'work.csv';prices=trial/'points.csv';done=trial/'done.json'
 if done.exists():
  v=rd(done);assert v['tag']==plan and v['csv']==sha(prices) and v['stats']==sha(costs)
  return
 tmp=trial/'packed.dat'
 u=run([app,f,data,tmp,costs],trial,'replay')
 assert 'verified '+str(key['frames'])+' frames, 33 arms'in(trial/'replay.log').read_text()
 aa=[255]+list(range(1,33));prices0=[]
 for j,raw in payload(baseByte,tmp,aa,int(key['frames'])):
  mask=0 if j==255 else j;sps=0
  if mask:sps=(0x6e00 if zone=='prior'else 0x6f00)+mask
  if not mask:assert raw==baseByte
  v=signal(raw,sps)if mask else raw
  tot=count(v);flag=tot-count(raw)
  assert flag==(0 if not mask else (48 if key['config']=='RA' and (key['seq']=='Johnny' or int(key['frames'])==41) else 24)) or (source and flag in (24,48))
  assert tot==ref+8*(len(v)-len(baseByte))
  if mask:(trial/f'{mask}.bin').write_bytes(v)
  q=dict(cohort=zone,case=k,cfg=key['config'],seq=key['seq'],start=key.get('start',0),frames=key['frames'],qp=key['qp'],mask=mask,method=name(mask),code=hex(sps),bits=tot,ref_bits=ref,signal_bits=flag,file_bytes=len(v),stream=hashlib.sha256(v).hexdigest(),reference=key['sha256'],delta_pct=100*(tot/ref-1))
  if k in lookup:
   t=lookup[k];q['rate_kbps']=tot*int(t['fps'])/int(key['frames'])/1000;q['anchor_kbps']=ref*int(t['fps'])/int(key['frames'])/1000
   for i in 'yuv':q[i]=t[i]
  prices0.append(q)
 assert len(prices0)==33
 write(prices,prices0);put(done,dict(tag=plan,usage=u,csv=sha(prices),stats=sha(costs)));tmp.unlink();log(zone,k,'ok',u['kib'])
def main(zone):
 pool=[x['case']for x in catalog]
 with cf.ThreadPoolExecutor(2)as jobs:list(jobs.map(lambda k:reprice(k,zone),pool))
 a=[];b=[]
 for k in pool:
  t=root/zone/'replay'/k
  a+=rows(t/'points.csv')
  b+=[dict(cohort=zone,case=k,**v)for v in rows(t/'work.csv')]
 assert len(a)==528 and len(b)==2112
 write(tables/(zone+'_points.csv'),a);write(tables/(zone+'_work.csv'),b)
if __name__=='__main__':main(cohort)
