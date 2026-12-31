from policy import *
from cells import parse
from axes import loadP
def predict_serial(f,r,b,n,tag='pnarrow',how='linear'):
 d=np.zeros(len(r),'i4');t=js(data/f'{tag}{b}.json')
 for rule in t[:n]:
  a=np.zeros(len(r),'u1')
  for key,k in rule['tests']:a=2*a+(f[key]>k)
  d+=np.asarray(rule['d'],'i4')[a]
 return estimate_row(r,d,how)
def base(f,n,typ):
 # Conditional row -> probability of actual branch, with half-step smoothing.
 return np.log2(1024/(np.where(n,2*f.astype(float)+1,1023-2*f.astype(float))))
def one(i):
 rec=source()[i];v,q,rem,tu,opt,both,code=parse(i);d=int(rec['bits'])
 t=100/d;n=v['n'].astype(int);count=n.sum()
 k=np.repeat(np.arange(len(n)),n);fr=v['fr'][k];poc=q['fr'][q['which']]
 zz=np.load(data/f'E{i}.npz');truth=zz['truth'];r=zz['pr']
 area=np.arange(len(r))-np.repeat(np.cumsum(n)-n,n)+(v['edge'][k]>0)
 orig=np.concatenate([q['r'],r]).astype('i4')
 goals=np.concatenate([q['truth'],truth]).astype('i4')
 split=len(q['t'])
 types=np.r_[np.zeros(split,'i4'),np.minimum(area+1,3)]
 times=np.r_[poc,fr]
 assert len(orig)==len(times)
 assert np.all(lut[orig[split:],goals[split:]]==lut[r,truth])
 power={}
 for j,b in enumerate(TYPES):
  features,y,x=mk(i,b)
  hit=types==j;assert np.array_equal(goals[hit],y)and np.array_equal(orig[hit],x)
  power[b]=(features,x,y)
 old=base(orig,goals,None)
 assert np.max(abs(lut[orig,goals]/32768-old))<.00002
 prec=old.sum();main={};controls=[];angular=[];out0=[]
 for label,size in models.items():
  pred=orig.copy();info=[];contrast=[]
  for j,b in enumerate(TYPES):
   f,x,y=power[b];hit=types==j;z=predict_serial(f,x,b,size[j])
   pred[hit]=z
   delta=old[hit]-base(z,y,None);info.append(t*delta.sum())
   if label in ('R2','R4'):
    if b=='A':
     alt,ay,ar=mk(i,b,'old');assert np.array_equal(ay,y)and np.array_equal(ar,x)
     for tag,features0 in [('old',alt),('pnarrow',alt)]:
      y0=predict_serial(features0,x,b,size[j],tag)
      dd=t*(old[hit]-base(y0,y,None)).sum()
      angular.append(dict(i=i,model=label,kind='oldRefit'if tag=='old'else'sameOld',baseline=dd,joint=info[-1],extra=info[-1]-dd))
    solo=predict_serial(f,x,b,size[j],'solo')
    contrast.append(t*(old[hit]-base(solo,y,None)).sum())
  g=old-base(pred,goals,None)
  actual=g.sum();sc=actual*t
  estimator=(lut[orig,goals]-lut[pred,goals]).sum()/32768
  assert abs(sum(info)-sc)<1.e-8
  if label in ('R2','R4'):
   controls.append(dict(i=i,model=label,solo=sum(contrast),mixed=sc,extra=sc-sum(contrast),**{b:info[j]-contrast[j]for j,b in enumerate(TYPES)}))
  if label in ('R2','R4','R6'):
   np.savez(cache/(label+'_'+str(i)+'.npz'),rows=pred.astype('u2'))
  out0.append(dict(i=i,model=label,group=rec['group'],role=rec['role'],title=rec['title'],start=rec['start'],frames=rec['frames'],qp=rec['qp'],bits=d,base=prec,difference=actual,percent=sc,net24=sc-t*24,net48=sc-t*48,nominal=t*estimator,first=t*g[times==0].sum(),later=t*g[times>0].sum(),positive=t*g.clip(0).sum(),negative=t*g.clip(max=0).sum(),**{b:k for b,k in zip(TYPES,info)},changed=int(np.sum(pred!=orig))))
  if label=='R4':
   byframe=np.bincount(times,g,minlength=32);main=[dict(i=i,fr=j,gain=val,share=t*val) for j,val in enumerate(byframe)]
 return out0,main,controls,angular
def summarise(z):
 t=[]
 for name,ix in groups().items():
  for m in models:
   v=[a for a in z if a['i']in ix and a['model']==m]
   y={k:np.mean([a[k]for a in v])for k in ['percent','net24','net48','nominal','first','later','positive','negative',*TYPES]}
   bits=sum(a['bits']for a in v)
   t.append(dict(scope=name,model=m,N=len(ix),**y,pooled=100*sum(a['difference']for a in v)/bits,wins=sum(a['percent']>0 for a in v),matches=sum(a['percent']>=.2 for a in v),min=min(a['percent']for a in v),max=max(a['percent']for a in v)))
   if m in ['R2','R4']:print(name,m,np.round([y[k]for k in ['percent','net24','first','later',*TYPES]],5),t[-1]['wins'],flush=True)
 write('summary',t)
if __name__=='__main__':
 with ProcessPoolExecutor(3)as ex:R=list(ex.map(one,range(40)))
 for name,t in zip(['points','frames','contrast','contrast_axes'],zip(*R)):write(name,sum(t,[]))
 summarise(sum([p[0]for p in R],[]))
