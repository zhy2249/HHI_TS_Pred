from group13 import *
def problem():
 p=np.load(work13/'pool.npz')
 q=np.load(work13/'idstats.npz')
 desc,B=build(p['g'],p['H'])
 return desc,B,q['g'],q['H'],q['n'],q['task']
def project(d,H,idx,lambda0,penalty=.12):
 ids=np.asarray(idx)
 M=H[:,ids[:,None],ids]
 R=M+np.eye(len(idx))*(lambda0+penalty*np.diagonal(M,axis1=1,axis2=2))[:,None,:]
 ans=np.zeros_like(d);ans[:,ids]=np.linalg.solve(R,d[:,ids,None])[...,0]
 return ans
def test(names,Y,P,task,file,point=False):
 rows=[]
 fields='gain num cost'.split()
 for i,r,H in packetsSummary(point):
  meta=co[i];w=100./(math.log(2)*int(meta['bits']))
  ix=r['id'];t=r['t'];seen=task[ix]>=0;assert (task[ix][seen]==t[seen]).all()
  a,b=Y[:,ix],r['g']
  if not np.all(seen):a[:,~seen]=P[:,t[~seen]]
  g=np.einsum('kti,ti->kt',a,b)*w
  h=np.einsum('kti,tij,ktj->kt',a,H,a)*w
  for k,n in enumerate(names):
   v=g[k].sum();q=h[k].sum()
   rows.append(dict(i=i,cfg=meta['cfg'],seq=meta['seq'],qp=meta['qp'],**n,gain=v-q*.5,num=v,cost=q))
 if not point:save13(file,rows)
 else:
  ag=report(rows,fields,list(names[0]));save13(file+'_points',rows);save13(file,ag)
 return ag if point else rows
def packetsSummary(point=False):
 if point:
  yield from readx13();return
 group=by([co[x['i']]for x in tab13('probe_select')],lambda v:v['cfg'])
 for cfg,l in group.items():
  ids=by(l,lambda v:v['seq'])
  out=np.zeros(1362,dtype=dtype);out['id']=np.arange(1362);x=np.zeros((1362,48,48))
  for i,A,H in readx13():
   if co[i]['cfg']!=cfg:continue
   ix=A['id'];qty=len(ids[co[i]['seq']])
   f=1./(len(ids)*qty*int(co[i]['bits']))
   out['t'][ix]=A['t'];out['n'][ix]+=A['n'];out['g'][ix]+=A['g']*f;x[ix]+=H*f
  k=out['n']>0;ref=l[0]['i'];out['g']*=int(co[ref]['bits']);x*=int(co[ref]['bits'])
  yield ref,out[k],x[k]
def readx13():yield from read_ids('select')
def history():
 M,B,g,H,n,t=problem()
 modes=dict(zero=[],offset=[0],level=[1],diff=[2],stage=[3],center=[4],adapt=[5],act=[6],path=[7],windows=[8,9,10,11],initial=[12],scalar=[0,1],base=[0,1,2],shift=[0,1,2,3,4,5],axes=[2,3,4,5,6,7],inner=[0,1,6],head=[0,1,12],facing=[0,1,2,6],total=list(range(8)),history=list(range(40,48)),short=list(range(24,32)),wide=list(range(13)),complete=list(range(13))+list(range(40,48)))
 names=[];Y=[];P=[]
 for state in [1,9,13,17]:
  p=B[state];x0=p[t];res=g-np.einsum('tij,tj->ti',H,x0)
  for tag,idx in modes.items():
   u=project(res,H,idx,64.)if idx else np.zeros_like(g)
   names.append(dict(state=state,tag=tag,k=len(idx)));Y.append(x0+u);P.append(p)
 out=test(names,np.stack(Y),np.stack(P),t,'columns',True)
 for state in [1,9,13,17]:
  l={c:{v['tag']:v['gain']for v in out if v['cfg']==c and v['state']==state} for c in ['LB','RA']}
  print(state,sorted([(k,round(l['LB'][k],5),round(l['RA'][k],5))for k in modes],key=lambda r:-r[1])[:9])
if __name__=='__main__':history()

