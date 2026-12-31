from ctc16 import *
from statistics import median
methods=['Current','567','Arc384','Arc512','Sum384','Sum512']
def measure():
 check_executables();rows=take('ctc');assert len(rows)==308;index={(v['cid'],v['label']):v for v in rows};assert len(index)==308
 def lane(cfg,core):
  vals=[]
  for x in sorted((v for v in points if v['cfg']==cfg and selected(v)),key=lambda v:v['qp']):
   assert all(index[x['cid'],v]['checked']==x['frames']for v in methods)
   # A warm-up pass followed by a six-order balanced rotation.
   for step in range(7):
    order=list(range(6))if step==0 else [(step-1+i)%6 for i in [0,1,5,2,4,3]]
    if cfg=='RA':order.reverse()
    block=[]
    for j,k in enumerate(order):
     name=methods[k]
     result=decode(x,index[x['cid'],name],key='t'+str(step),core=core,order=j)
     block.append(dict(seq=x['seq'],qp=x['qp'],cfg=cfg,cycle=step,**result))
    vals.extend(block)
    print(x['case'],step,' '.join(r['label']+'='+str(round(r['cpu'],3))for r in block),flush=True)
  return vals
 with cf.ThreadPoolExecutor(2)as pool:
  results=[pool.submit(lane,'LB',2),pool.submit(lane,'RA',6)]
  raw=sum([future.result()for future in results],[])
 export('times',raw)
def report_time():
 raw=take('times');assert len(raw)==252
 out=[]
 for id0,rs in by(raw,lambda v:v['cid']).items():
  lanes=by([v for v in rs if v['cycle']!='0'],lambda v:v['label'])
  r=next(q for q in take('panel') if q['cid']==id0);assert selected(r)
  tick=lambda key:median(float(a['cpu'])for a in lanes[key])
  for k,z in lanes.items():
   assert sorted(int(v['order'])for v in z)==list(range(6))
   assert len(set(v['core']for v in z))==1
   main=tick('Current');orig=tick('567');old=tick('Arc512')
   land=lambda kk,what:median(float(a[what])for a in lanes[kk])
   info=dict(cid=id0,seq=r['seq'],qp=r['qp'],cfg=r['cfg'],frames=r['frames'],start=r['start'],label=k,seconds=tick(k),current=main,timepct=100*tick(k)/main,vs567=100*tick(k)/orig,vsArc512=100*tick(k)/old,vsArc384=100*tick(k)/tick("Arc384"),
    minimum=min(float(a['cpu'])for a in z),maximum=max(float(a['cpu'])for a in z),app=land(k,'secs'),wall=land(k,'wall'),wallpct=100*land(k,'wall')/land('Current','wall'),peak=max(int(a['kib'])for a in z),perM=(tick(k)-orig)*1e6/(int(r['regular'])+int(r['ep'])))
   out.append(info)
 export('time_points',out);res=[]
 for cfg in ['LB','RA','all']:
  for k in methods:
   data=[z for z in out if z['label']==k and cfg in (z['cfg'],'all')]
   res.append(dict(cfg=cfg,label=k,n=len(data),**{v:mean(q[v]for q in data)for v in ['timepct','vs567','vsArc512','vsArc384','wallpct','perM']},pooled=100*sum(q['seconds']for q in data)/sum(q['current']for q in data),worst=max(q['timepct']for q in data)))
 export('time_summary',res)
 for v in res:print(v['cfg'],v['label'],*[round(v[w],3)for w in ['timepct','vs567','worst']])
if __name__=='__main__':
 if not (tb16/'times.csv').exists():measure()
 report_time()
