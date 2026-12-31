from measures import *
def bank(i,b,name,selector=None,rho=1.,span=1):
 key=cache/f'new_{i}_{name}.npy'
 if selector is None and key.exists():return np.load(key)
 if name=='anchor':return baseline(i,b)['bank']
 B=get(name) if selector is None else None
 z=[]
 for s in observations(i,b):
  a=s[0];h,w=s[1].shape[1:]
  vs=[]
  for t in range(6 if b else 4):
   pair=operands(h,w,B,t,b)if selector is None else selector(h,w,t,b)
   v=feature(s,pair,rho,span);tag=chargeflag(a,v,b,t)
   vs.append(vectors(v,tag,t))
  z.append(np.stack(vs,1))
 z=np.concatenate(z)
 if selector is None:np.save(key,z)
 return z
def alter(x,d):
 z=x.copy()
 for k in [0,1,2,3,4,5,6,8]:z[...,k]+=d
 return z
def constrained(y,kind,mode):
 if mode=='explicit':return y
 c=np.arange(y.shape[1])[None,:,None]
 s=np.arange(4)[None,None,:]
 if mode=='free':w=-2
 elif mode=='full':w=np.where(c==s,-2,1e15)
 elif mode.startswith('bit'):
  u,v=int(mode[3]),int(mode[4])
  x=[s&1,s//2,(s&1)^(s//2)][u];t=[c&1,c//2,(c&1)^(c//2)][v]
  w=np.where(x==t,-1,1e15)
 else:raise ValueError(mode)
 assert kind==0
 return alter(y,w)
def output(i,b,r,cand,tag,mode):
 m=r['meta'];old=r['best'];bad=r['bad'];guess=r['guess']
 slot=cand[:,-1];mask=slot>=0;actual=m[:,6]>=5
 pc=lambda x:pct(i,x.sum())
 dif=old-cand;v=bad-cand;g=guess-cand
 assert min(v[:,0]-dif[:,0])>=-1.e-8
 return dict(i=i,b=b,name=tag,rule=mode,n=len(m),on=int(sum(mask)),marks=int(sum(actual)),fromDCT=int(sum(mask&~actual)),toDCT=int(sum(~mask&actual)),raw=pc(dif[:,0]),local=pc(dif[:,1]),post=pc(dif[:,2]),coef=pc(dif[:,3]),alt=pc(dif[:,4]),feeCheck=pc(dif[:,5])if i<23 else '',rate=pc(dif[:,6]),dist=pc(dif[:,7]),overhead=pc(dif[:,8]),guess=pc(g[:,0]),worst=pc(v[:,0]),regret=pc(np.maximum(-dif[:,0],0)),expand=pc(np.maximum(dif[:,0],0)),first=pc(dif[:,0]*(m[:,0]==0)),positive=pc(dif[:,0]*actual),nonmts=pc(dif[:,0]*~actual))
def test(x):
 i,b,tags=x
 r=baseline(i,b);z=[]
 for tag in tags:
  y=bank(i,b,tag)
  modes=['explicit']
  if not b:modes+=['bit00','bit11','bit22','full','free']
  for mode in modes:
   u=constrained(y,b,mode);new=select(r['d'],pick(u))
   z.append(output(i,b,r,new,tag,mode))
 return z
def agg(z,name):
 tags=['raw','local','post','coef','alt','rate','dist','overhead','guess','worst','regret','expand','first','positive','nonmts']
 res=[]
 for group in ['learn','select','eval','LB8','RA1','LB21','RA5','L26']:
  ii=groups()[group];part=[v for v in z if v['i']in ii]
  for key in sorted(set((x['b'],x['name'],x['rule'])for x in part)):
   t=[x for x in part if (x['b'],x['name'],x['rule'])==key]
   if sorted(x['i']for x in t)!=sorted(ii):continue
   res.append(dict(split=group,b=key[0],name=key[1],rule=key[2],**{k:np.mean([x[k]for x in t])for k in tags}))
 write(name,res);return res
def initial():
 tasks=[(i,b,(['anchor']if not b else [])+[f'{k}{b}{m}_{j}' for k in ['cold','old']for m in (range(1)if b else range(2))for j in [0,5] if m==0 or j==5])for b in (0,1) for i in ids('learn')+ids('select')]
 with ProcessPoolExecutor(6)as ex:z=sum(ex.map(test,tasks),[])
 write('survey',z);res=agg(z,'survey_mean')
 for t in res:
  if t['rule']in ['explicit','bit00','full']and (t['split']=='select'or t['rule']=='explicit'):print(t['split'],t['name'],t['rule'],np.round([t[k]for k in ['raw','local','post','alt','guess','worst','expand']],4))
if __name__=='__main__':initial()
