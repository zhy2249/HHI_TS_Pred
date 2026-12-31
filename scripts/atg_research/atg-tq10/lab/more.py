from validate import *
import atoms,pool,bound,paid,price
def one(job):
 i,mode=job;poolrow,q=pool.calc(job);ref=bound.go(job)
 p,h=get(i,mode);b=int(points()[i-6]['whole_bits'])
 r=[]
 for sub in [1,2]:
  z=np.load(cache/f'atom{mode}{sub}.npy')[:12].mean(0)
  for x in range(0,len(p),1800):
   s=slice(x,x+1800);a,others,v=atoms.compute_atoms(p[s],h[s],mode,sub)
   for typ in ['F','net','joint','safe','defend','linear']:
    param=atoms.mkmodel(z,typ);m=param[h[s,4].astype(int)]
    c=np.take_along_axis(a,m[:,:,None],axis=2)[:,:,0];g=v-np.minimum(c.min(1),others)
    cheapest=a[:,:,0];origin=cheapest-v[:,None];inc=origin<=1e-8
    fr=((origin.clip(0,1)-(c-v[:,None]).clip(0,1))*(~inc)).sum(1)
    r.append((typ,sub,g.sum(),fr.sum(),g.clip(0).sum(),g.clip(max=0).sum()))
 y=[]
 for typ,sub in dict.fromkeys((q[0],q[1])for q in r):
  z=np.sum([j[2:]for j in r if j[:2]==(typ,sub)],axis=0)*100/b
  y.append(dict(i=i,mode=mode,sub=sub,name=typ,g=z[0],freedom=z[1],positive=z[2],negative=z[3]))
 mf=read(out/'paid.csv');ang=max((a for a in mf if a['mode']==mode),key=lambda u:float(u['free']))
 c,d=lookup2(int(ang['c'])),lookup2(int(ang['d']))
 z=np.load(cache/f'mat{mode}{i}.npy')
 g=paid.gauge(z,h,[(c,d)])[:,0]
 w=dict(i=i,mode=mode,c=int(ang['c']),d=int(ang['d']),oracle=100/b*g.clip(0).sum(),bitBoth=100/b*(g.clip(0)-1).sum(),onlyWin=100/b*(g-1).clip(0).sum())
 return poolrow,q,ref,y,w
def lookup2(v):return list(ticks).index(v)
if __name__=='__main__':
 with ProcessPoolExecutor(4)as ex:list(ex.map(price.calc,it.product(ids('eval'),['fixed','occupied'])))
 obs=[];diag=[];atom=[];pai=[];rules=[]
 for mode in ['fixed','occupied']:
  with ProcessPoolExecutor(4)as ex:q=list(ex.map(one,it.product(ids('learn','select','eval'),[mode])))
  obs+=sum([v[0]for v in q],[]);diag+=[v[2]for v in q];atom+=sum([v[3]for v in q],[]);pai+=[v[4]for v in q]
  Y=np.stack([v[1]for v in q]);a=Y[:12].mean(0)
  for label,score in [('F',a[:,1]),('G',a[:,0]),('net',a[:,0]+a[:,1])]:
   ix=np.unravel_index(np.argmax(score[:,:,1:]),score[:,:,1:].shape);action,tag,t=map(int,ix);t+=1
   for i,v in enumerate(Y):
    r=v[action,:,tag,t]
    rules.append(dict(i=i+6,mode=mode,objective=label,pair=action//2,rotate=action%2,tag=tag,tick=pool.TICK[t],gain=r[0],F=r[1],loss=r[2],positive=r[3]))
 save('collective',obs);save('four',diag);save('atomtest',atom);save('flags',pai);save('syndrome',rules)
