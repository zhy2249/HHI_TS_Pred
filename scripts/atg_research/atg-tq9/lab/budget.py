from base import *
def stress():
 rs=[];plans=[]
 for i in range(6):
  p=np.load(B/f'p{i}.npz')['h'];h=np.load(B/f's{i}.npz')['t'];b=int(rows[i]['whole_bits'])
  v=np.load(B/f'v{i}.npy');a=p[:,0].astype(int);w=p[:,1];f=w.sum();c=100/b
  assert np.array_equal(v[:,1],a)
  for gate,z in [('all',w>0),('nonIBC',h[a,12]==0),('first',(p[:,2]==0)&(h[a,12]==0)),('later',(p[:,2]!=0)&(h[a,12]==0)),('dense',(h[a,7]>=8)&(h[a,12]==0)),('first8',(p[:,2]==0)&(h[a,7]>=8)&(h[a,12]==0))]:
   for n in [1,2,4,6,8]:
    rt=p[:,9:9+2*n:2];gt=p[:,10:10+2*n:2]
    for cut in [0.25,1.,2.,8.,1e5]:
     run=(rt<=cut)&z[:,None];cand=(gt*run).max(1)
     load=run.sum(1)
     plans.append(dict(i=i,gate=gate,K=n,cap=cut,gain=c*w@cand,meanLoad=w@load/f,paid=w@load,active=w@(load>0),new=w@(cand>0),hitPerPaid=(w@cand)/max(w@load,1),tus=f))
  for price in [.02,.05,.1,.2,.4]:
   g=p[:,4];s=np.argsort(-g);remainder=np.clip(price*f-np.r_[0.,np.cumsum(w[s])[:-1]],0,w[s])
   t=g[s[np.where(remainder>0)[0][-1]]];dual=c*(price*f*t+w@np.maximum(0,g-t));assert abs(dual-c*remainder@g[s])<1e-8
   ix=np.argsort(p[:,9],kind='stable');x=np.clip(price*f-np.r_[0.,np.cumsum(w[ix])[:-1]],0,w[ix])
   rs.append(dict(i=i,cap=price,oracle=dual,threshold=t,gate=c*x@p[ix,10],gateBound=c*x@g[ix]))
 write('dual',rs);write('plans',plans)
 for scenario,k,cap in [('all',4,1e5),('all',8,1e5),('nonIBC',8,1e5),('first',4,1e5),('first',8,1e5),('first',8,8),('first',8,2),('first',8,1),('later',8,1e5),('first8',8,1e5)]:
  y=[r for r in plans if r['gate']==scenario and r['K']==k and r['cap']==cap]
  print(scenario,k,cap,np.round([np.mean([r[key] for r in y])for key in ['gain','meanLoad']],5))
def data():
 v=read(B/'dq8_activity.csv');pts=read(B/'dq8_points.csv');anchors=read(B/'dq8_inputs.csv')
 u=next(r for r in anchors if r['case']==rows[18]['case']and r['side']=='Current')
 y=read(B/'sources.csv')[18]
 for c,d in [('hash','stream_sha'),('rec','recon_sha'),('cfg','cfg_sha'),('cfgseq','seq_sha'),('raw','raw_sha')]:assert u[c]==y[d]
 assert u['bits']==rows[18]['whole_bits']
 out=[]
 for a,t in zip(v,pts):
  assert a['case']==t['case'];p=float(t['time_pct']);avg=(int(a['ends'])+int(a['edits']))/int(a['blocks'])
  for overhead in (0,0.5,1.0):
   for k in (4,8):
    out.append(dict(case=a['case'],slots=k,otherOverhead=overhead,oldIncrement=p,originalMean=avg,maxInvocationShare=(2-overhead)*avg/(p*k),maxCalls=int(int(a['blocks'])*(2-overhead)*avg/(p*k))))
 write('scale',out)
if __name__=='__main__':stress();data()
