from thirteen import *
import math,numpy as np
def arrays(part):
 ref={r['i']:r for r in tab11('verified_'+part)if r['label']=='Pulse8'}
 obs={r['i']:r for r in tab13('snap_'+part)}
 for u in tab13('probe_'+part):
  i=u['i'];v=co[i];q=ref[i]
  assert v['part']==part and u['digest']==q['digest'] and u['n']==v['regular']and u['shifted']==obs[i]['shifted']
  A=np.fromfile(work13/(i+'.gram'),'f8').reshape(37,1+64*65)
  assert int(A[:,-1].sum())==int(u['n'])
  t=A[:,64:-1].reshape(-1,64,64)
  yield i,A[:,:64],t+np.tril(t,-1).swapaxes(1,2),A[:,-1]
def masks():
 v0=[0,1,2,3,4,5,6,7];vf=[8,9,10,11];va=[12,13,14,15];dirs=[i for i in range(16,32)];cx=[i for i in range(32,56)]
 return {'bias':[0],'base':v0,'contrast':[8],'impulse':[9,10],'storage':vf,'start':[12],'offset':[8,12],'state':vf+va,'transfer':vf+dirs,'old':va+cx,'simple':[8,9,10,11,12,28,30,50,53],'hidden':vf+va+dirs,'joint':v0+vf+va,'slow':vf+va+list(range(48,56)),'dual':vf+va+cx,'prompt':v0+vf+va+dirs,'all':list(range(64))}
def collect():
 g=np.zeros((37,64));H=np.zeros((37,64,64));n=np.zeros(37)
 for i,a,b,c in arrays('train'):g+=a;H+=b;n+=c
 with (work13/'population.npz').open('wb')as f:np.savez_compressed(f,g=g,H=H,n=n);f.flush();os.fsync(f.fileno())
 return g,H,n
def design(g,H,n):
 points=[];weights=[]
 for name,idx in masks().items():
  ix=np.array(idx)
  for r in [.015,.15]:
   for group in ('all','local'):
    q=np.zeros_like(g);p=np.zeros(37);tasks=[list(range(37))]if group=='all'else [[k]for k in range(37)]
    for rows in tasks:
     h=H[rows].sum(0)[ix[:,None],ix];d=g[rows].sum(0)[ix]
     R=h+np.diag(r*np.diag(h)+4.)
     est=np.linalg.solve(R,d)
     q[np.ix_(rows,ix)]=est
    signal=float((g*q).sum());cost=float(np.einsum('ij,ijk,ik',q,H,q))
    points.append(dict(id=len(points),key=name,k=len(ix),reg=r,group=group,train=signal-.5*cost))
    weights.append(q)
 return points,np.stack(weights)
def roll():
 spec,B=design(*collect());rows=[];units=[]
 for i,g,H,n in arrays('select'):
  v=co[i];a=100/(math.log(2.)*int(v['bits']))
  y=np.einsum('ijk,jk->ij',B,g)*a;d=np.einsum('ijk,jkl,ijl->ij',B,H,B)*a
  for k,info in enumerate(spec):
   p=y[k].sum();h=d[k].sum()
   rows.append(dict(i=i,seq=v['seq'],cfg=v['cfg'],qp=v['qp'],**info,num=p,den=h,gain=p-h*.5,half=p*.5-h*.125))
   if info['reg']==.015 and info['group']=='local':
    units.extend(dict(i=i,seq=v['seq'],cfg=v['cfg'],task=j,key=info['key'],gain=y[k,j]-.5*d[k,j])for j in range(37))
 agg=report(rows,['num','den','gain','half'],list(spec[0]));save13('signals',agg)
 save13('signals_points',rows);save13('signals_tasks',report(units,['gain'],['key','task']))
 save13('signals_clips',report(rows,['num','den','gain'],['id','seq']))
 with (work13/'trial.weights').open('wb')as f:B.astype('f').tofile(f);f.flush();os.fsync(f.fileno())
 for cfg in ('LB','RA'):
  print(cfg,[(x['id'],x['key'],x['reg'],x['group'],round(x['gain'],5))for x in sorted([r for r in agg if r['cfg']==cfg],key=lambda q:-q['gain'])[:10]])
if __name__=='__main__':roll()

