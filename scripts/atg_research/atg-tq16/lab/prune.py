from capacity import *
# Exact regret after losing one slot for one endpoint. Aggregate by area and side.
def changes(i):
 b=baseline(i,0);a=b['meta'];u=group(i).reshape(len(a),-1,4,11)
 d=b['d'];old=b['best']
 result=[]
 for size in (0,16,32,64,128,256):
  keep=(a[:,1]*a[:,2]==size)if size else np.ones(len(a),bool)
  base=u[keep,:4].reshape(-1,16,11)
  anchor=old[keep];p=d[keep]
  for phase in range(4):
   y=u[keep,4:,phase]
   for t in range(4):
    kill=(anchor[:,9]==phase)&(anchor[:,10]==t)
    other=anchor.copy()
    if kill.any():other[kill]=select(p[kill],pick(np.delete(base[kill],t*4+phase,axis=1)))
    sel=(y[:,:,0]<other[:,None,0]);H=np.where(sel[:,:,None],y,other[:,None,:])
    gain=anchor[:,None,:]-H;c=pct(i,gain.sum(0));harm=pct(i,-np.minimum(gain[:,:,0],0).sum(0))
    gone=pct(i,(other[:,0]-anchor[:,0]).sum())
    for j,v in enumerate(c):
     result.append(dict(i=i,n=size,s=phase,t=t,a=4+j,fee=gone,paid=v[0],local=v[1],post=v[2],alt=v[4],harm=harm[j],n0=keep.sum(),new=int(sel[:,j].sum())))
 return result
def summarize(r):
 # score protects against price and error transfer. One common held-out-independent choice per area.
 a=np.array([[x[k]for k in ['paid','local','post','alt','fee','harm']]for x in r]).reshape(17,-1,6)
 p=a[:12].mean(0);z=a[12:].mean(0)
 t=np.array([[x[k]for k in ['n','s','t','a']] for x in r[:len(p)]])
 key=p[:,:4].min(1);d=[]
 for area in sorted(np.unique(t[:,0])):
  for label,c in [('new',t[:,3]<24),('all',t[:,3]>0)]:
   for obj,val in [('robust',key),('raw',p[:,0])]:
    u=np.where((t[:,0]==area)&c)[0];j=u[val[u].argmax()]
    d.append(dict(area=area,scope=label,criterion=obj,s=t[j,1],t=t[j,2],atom=t[j,3],low=val[j],**{'tr'+str(k):x for k,x in enumerate(p[j])},**{'dev'+str(k):x for k,x in enumerate(z[j])}))
 return d
if __name__=='__main__':
 with ProcessPoolExecutor(5)as ex:r=sum(ex.map(changes,ids('learn')+ids('select')),[])
 z=summarize(r);write('single',z)
 for t in z:
  if t['criterion']=='robust':print(t['scope'],t['area'],t['s'],t['t'],t['atom'],np.round([t[k]for k in ['low','tr0','dev0','dev1','dev2','dev3']],6))
