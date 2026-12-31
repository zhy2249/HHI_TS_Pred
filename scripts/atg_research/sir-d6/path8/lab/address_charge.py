from eight import *
import numpy as np
names=['base','total','residue','spread','tilt','members','history','response','combined','vector']
keys=[[0,1],[0,1,2,3],[0,1,2,3,4],list(range(14)),[5,6,7,8,9,10,11,12,13],list(range(26,56)),[16,17,18,21,22,24,25],list(range(14,26)),list(range(26)),list(range(56))]
def learn():
 a=np.fromfile(work8/'ad8.raw',np.float64).reshape(2,37,57,56).sum(0)
 h=a[:,:56];h=h+np.tril(h,-1).transpose(0,2,1);g=a[:,56];p=np.zeros((10,37,56),np.float32)
 for n,k in enumerate(keys):
  x=h[:,k][:,:,k]
  m=np.linalg.solve(x+np.eye(len(k))*32,g[:,k,None])[:,:,0]
  p[n][:,k]=np.clip(m,-2,2)
 with (work8/'address8.f').open('wb')as f:p.tofile(f);f.flush();os.fsync(f.fileno())
 save8('ad_w',[dict(method=names[i],role=j,**{'w'+str(k):p[i,j,k]for k in range(56)})for i in range(len(names))for j in range(37)])
def test():
 a=[];track=[];tags={q['id']:q['key']for q in read(d5/'tables/targets.csv')}
 for i,b in by(tab8('ad_eval'),lambda z:z['i']).items():
  m=co[i];assert m['part']=='select';den=int(m['bits'])
  v=dict(i=i,seq=m['seq'],cfg=m['cfg'],qp=m['qp'])
  for j,name in enumerate(names):
   f=lambda q:float(q[f's{j}'])*100/den
   a.append(dict(**v,method=name,gain=sum(f(q)for q in b),cost=sum(float(q['paid'])*100/den for q in b),calls=sum(int(q['n'])for q in b),flip=sum(int(q[f'm{j}'])for q in b)))
   for q in b:track.append(dict(**v,method=name,task=q['task'],key=tags[q['task']],gain=f(q)))
 save8('ad_pts',a);save8('ad_roles',report(track,['gain'],['method','task','key']))
 z=report(a,['gain','cost'],['method'])
 for u in z:
  d=[v['gain']for v in a if v['cfg']==u['cfg']and v['method']==u['method']]
  u.update(wins=sum(x>0 for x in d),low=min(d),high=max(d))
  print(u['cfg'],u['method'],*[round(u[k],6)for k in ('gain','cost','wins','n')])
 save8('ad_summary',z)
if __name__=='__main__':learn()if len(sys.argv)==1 else test()
