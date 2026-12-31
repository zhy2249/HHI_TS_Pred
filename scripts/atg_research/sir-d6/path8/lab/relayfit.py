from eight import *
import numpy as np
families=[('lut_all',range(30),30),('lut4',range(30),4),('lut1',range(30),1),('key_all',range(30,52),22),('key4',range(30,52),4),('key2',range(30,52),2),('key1',range(30,52),1),('all',range(52),52),('max8',range(52),8),('max4',range(52),4),('max2',range(52),2),('max1',range(52),1),('base',range(51,52),1),('atom',range(30,42),12)]
def solve():
 v=np.fromfile(work8/'relay8.g',np.float64).reshape(2,49,53,52).sum(0)
 w=np.zeros((14,49,52),np.float32)
 rec=[]
 for j,(name,b,n) in enumerate(families):
  for t in range(49):
   q=v[t,:52];h=q+np.tril(q,-1).T+np.eye(52)*48;g=v[t,52]
   a=[];c=[i for i in b if h[i,i]>48]
   if not c:continue
   if n>=len(c):a=c
   else:
    for k in range(n):
     u=g[c];d=np.diag(h)[c].copy()
     if a:
      K=h[np.ix_(c,a)];P=K@np.linalg.inv(h[np.ix_(a,a)])
      u=u-P@g[a];d-=(P*K).sum(1)
     assert (d>0).all()
     z=np.argmax(u*u/d);a.append(c.pop(z))
   sol=np.linalg.solve(h[np.ix_(a,a)],g[a])
   w[j,t,a]=np.clip(sol,-1,1);rec.append(dict(model=name,task=t,cols=' '.join(map(str,a)),parameter=len(a),projection=.5*float(sol@g[a])/np.log(2)))
 save8('relay_choice',rec)
 with (work8/'relay8.f').open('wb')as f:w.tofile(f);f.flush();os.fsync(f.fileno())
def score():
 a=[];s=[];meta=tab8('relay_choice')
 for (i,k),q in by(tab8('relay8'),lambda r:(r['i'],int(r['k']))).items():
  assert len(q)==49
  u=co[i];assert u['part']=='select'
  n=int(u['regular'])+int(u['ep']);assert sum(int(v['n'])for v in q)==n
  v=dict(i=i,seq=u['seq'],cfg=u['cfg'],qp=u['qp'],model=families[k][0])
  f=lambda x:float(x['bits'])*100/int(u['bits'])
  a.append(dict(**v,gain=sum(f(m)for m in q),calls=sum(int(r['calls'])for r in q)/n,changed=sum(int(r['changed'])for r in q)*100/n))
  for r in q:s.append(dict(**v,task=r['task'],gain=f(r)))
 save8('relay_points',a)
 z=report(a,['gain','calls','changed'],['model'])
 for r in z:
  q=[t['gain']for t in a if t['model']==r['model']and r['cfg']==t['cfg']]
  r.update(win=sum(y>0 for y in q),worst=min(q),best=max(q),parameters=sum(int(t['parameter'])for t in meta if t['model']==r['model']))
 save8('relay_summary',z);save8('relay_tasks',report(s,['gain'],['model','task']))
 for key,rows in by(z,lambda r:r['model']).items():
  print(key,rows[0]['parameters'],*[round(r[k],5) for r in rows for k in ('gain','calls','win')])
if __name__=='__main__':solve()if len(sys.argv)==1 else score()
