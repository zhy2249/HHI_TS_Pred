from twelve import *
import numpy as np
def src(part):
 for v in tab12('direct_'+part):
  f=co[v['i']];assert f['part']==part
  yield v,f
def fit():
 Z=np.zeros((16,48*49+1))
 for v,q in src('train'):
  z=np.fromfile(work12/(v['i']+'.lag'),dtype='f8').reshape(Z.shape)
  assert z[:,-1].sum()==int(v['n'])
  Z+=z
 g=Z[:,:48];A=Z[:,48:-1].reshape(-1,48,48);A=A+np.tril(A,-1).swapaxes(-1,-2)
 n=Z[:,-1]
 rules=[('nearest',[0,1,2,3]),('far',range(4,8)),('both',range(8)),('energy',range(8,16)),('recent',range(16,24)),('static',range(24,28)),('shape',range(8,24)),('weights',range(16)),('short',np.r_[0:4,8:12,16:20,24:40]),('dynamic',range(24)),('bias',range(28)),('strong',range(32)),('all',range(48)),('gate',np.r_[0:8,32:48]),('far2',np.r_[0:7,8:15,16:23,24:48]),('joint',range(48))]
 w=np.zeros((16,16,48));table=[]
 for k,(name,q0)in enumerate(rules):
  ix=np.array(q0);sets=[[i]for i in range(16)]if k<15 else [list(range(16))]
  for rows in sets:
   a=A[rows].sum(0)[ix[:,None],ix];d=g[rows].sum(0)[ix]
   v=np.linalg.solve(a+np.diag(np.diag(a)*.025+4.),d)
   for j in rows:w[k,j,ix]=v
  table.append(dict(j=k,label=name,k=len(ix),total=round(float((g*w[k]).sum()),3)))
 save12('sign_cases',table)
 with (work12/'lag.weights').open('wb')as f:w.astype('f').tofile(f);f.flush();os.fsync(f.fileno())
def roll():
 rows=tab12('sign_charges')
 for r in rows:
  z=co[r['i']];r.update(seq=z['seq'],cfg=z['cfg'],qp=z['qp'])
 fields='outside inside early late gain'.split()
 agg=report(rows,fields,['j']);clips=report(rows,fields,['j','seq'])
 for r in agg:
  v=[z for z in clips if z['j']==r['j']and z['cfg']==r['cfg']]
  r.update(label=tab12('sign_cases')[int(r['j'])]['label'],positive=sum(x['gain']>0 for x in v),low=min(x['gain']for x in v),top=max(x['gain']for x in v))
 save12('sign_test',agg);save12('sign_clips',clips)
 for k,v in by(agg,lambda x:x['j']).items():print(k,v[0]['label'],*[round(r['gain'],5)for r in v])
if __name__=='__main__':
 fit()
 subprocess.run([work12/'test12','select'],check=True)
 roll()
