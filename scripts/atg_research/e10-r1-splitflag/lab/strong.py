from select0 import Surface
from models import *
def fulls():
 hv=cc.defaultdict(lambda:np.zeros((83,83)));nr=cc.Counter()
 ticks=np.r_[np.full(20,4),np.full(32,1/math.log(2.)),np.ones(30)]*math.log(2.)/64
 doc=get('bvi');b=np.memmap(root/'work/bvi_aligned.bin',mode='r',dtype='u1').reshape(-1,86)
 cuts=np.cumsum([0]+[int(q['used'])for q in doc]);keys=np.arange(82)
 for j,r in enumerate(doc):
  if r['phase']=='check':continue
  n=int(r['used']);cfg=r['cfg'];s=hv['exact_'+cfg];nr[cfg]+=math.sqrt(n)
  for k in range(cuts[j],cuts[j+1],4096):
   z=b[k:min(k+4096,cuts[j+1])];x=z[:,4:]
   f=(v[keys,x&63]-center)*ticks; f[x==255]=0.
   y=z[:,1]>>1;raw=z[:,0]+256*(z[:,1].astype(float)%2)
   p=1./(1.+np.exp(-f[:,52:].sum(axis=1))*(1023-2*raw)/(1+2*raw))
   s[:-1,:-1]+=((f.T*(p*(1-p)))@f)/math.sqrt(n);s[-1,:-1]+=(f.T@(p-y))/math.sqrt(n)
 s=Surface('bc')
 for i,c in enumerate(['LB','RA']):
  z=hv['exact_'+c]/nr[c];s.h[i]=z[:-1,:-1];s.g[i]=z[-1,:-1]
 return s
def screen():
 s=fulls();cheap={i for i in bi if not trail(i)};nib={i for i in ai if np.ptp(w[i])<16}
 choices=refs()
 def add(m,tag):
  if not any(list0(m)==e['keys']for e in choices):choices.append(arm(len(choices)+1,'T%03d'%(len(choices)+1),m,role=tag))
 for label,pool,must,st,cap in [('AB',ai|bi,(ai,bi),bi&set(range(20,36)),60),('ABC',ai|bi|ci,(ai,bi,ci),ci,60),('Tight',ai|bi|ci,(ai,bi,ci),ci-fixed('C26 C16'),30),('AC',ai|ci,(ai,ci),ci,60),('BC',bi|ci,(bi,ci),ci,30),('AN',nib|ci,(ai,ci),ci,60),('BN',cheap|ci,(bi,ci),ci,30),('Lite',nib|cheap|ci,(ai,bi,ci),ci,60)]:
  pool0=s.best(st,pool,cap=cap,need=must,depth=15 if label=='AB'else 6,beam=12)
  for item in pool0[:16]:add(item[3],label)
 cases=get('swaps')
 for g in ('A','B'):
  for t in sorted([r for r in cases if r['enter'][0]==g],key=lambda r:float(r['robust']))[:6]:
   add(ci-fixed(t['drop'])|fixed(t['enter']),'single')
 for t in get('pool_scores')[3:]:
  if t['id']in ('16','28','32','41','50','60','70','84','95','111'):add(fixed(t['keys']),'first')
 for n in ('A17 B17','A17 B24','A17 B09','A08 B09','A17 B13'):
  for d in ('C20 C26','C15 C26','C16 C26'):
   add(ci-fixed(d)|fixed(n),'pair')
 for t in (26,15,16):add(ci-{52+t},'trim')
 for n in ('A17','A08','B09','B13','B17','B24','B25'):add(fixed(n),'standalone')
 s=meta/'all.list';emit(choices,s)
 run([root/'bin/bvicost',root/'work/bvi_aligned.bin',s,root/'work/all.csv'],root/'log','cost_all')
 data=idx(rows(root/'work/all.csv'),'method','point');refs0=get('bvi')
 final=[]
 for q in choices:
  y=q.copy()
  for p0 in ('pick','check'):
   for cfg in ('LB','RA'):
    tags=[r for r in refs0 if r['phase']==p0 and r['cfg']==cfg]
    ns=np.array([float(r['used'])for r in tags])
    v0=np.array([float(data[str(q['id']),r['ordinal']]['bits'])-float(data['3',r['ordinal']]['bits'])for r in tags])/ns
    y[p0+'_'+cfg]=1e6*np.average(v0,weights=np.sqrt(ns))
    y[p0+'_'+cfg+'_pooled']=1e6*np.average(v0,weights=ns)
  y['mean']=(y['pick_LB']+y['pick_RA'])/2
  y['risk']=max(y[k]for k in ('pick_LB','pick_RA','check_LB','check_RA'))
  final.append(y)
 write(tables/'bvi_screen.csv',final)
 print(len(final))
 for group in ('AB','ABC','AC','BC','Lite','Tight','first','pair','AN','BN','single'):
  a0=[f for f in final if f['role']==group]
  if not a0:continue
  for sort in ('mean','risk'):
   t=min(a0,key=lambda v:v[sort]);print(group,t['id'],t['n'],*[round(t[k])for k in ('pick_LB','pick_RA','check_LB','check_RA')],t['added'],'-',t['removed'])
if __name__=='__main__':screen()
