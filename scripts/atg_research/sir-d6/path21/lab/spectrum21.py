from twentyone import *
import numpy as np,math
from residual20 import G,K
D=38
def meter(part):
 a=np.fromfile(work21/(part+'.mom'),'<f8').reshape(147,1+D+D*D)
 n=a[:,0];g=a[:,1:1+D];h=a[:,1+D:].reshape(147,D,D)
 h=h+np.tril(h,-1).transpose(0,2,1)
 v=tab21('mom_'+part)
 assert len(v)==len(set(z['i']for z in v)) and {z['i']for z in v}=={i for i,r in co.items()if r['part']==part}
 if part=='select':
  refs={z['i']:z for z in tab18('verified_select')if z['label']=='Wave18'}
  for z in v:
   b=refs[z['i']];assert all(z[k]==b[u]for k,u in [('active','active'),('writes','paths'),('digest','digest')])
 else:
  refs={z['i']:z for z in tab20('gradient')}
  assert all(z['digest']==refs[z['i']]['hash']for z in v)
 assert n[:49].sum()==sum(int(z['active'])for z in v)and n[49:].sum()==sum(int(z['writes'])for z in v)
 assert np.min(np.linalg.eigvalsh(h))>-1.e-5
 inv=100/math.log(2)/sum(int(co[r['i']]['bits'])for r in v)
 return n,g,h,inv
def logical():
 return [[t for t in range(37)if G[t]==g]for g in range(20)]
def pieces(k,role,side):
 return [t for j in role for t in ([j]if side==0 else[49+2*j,50+2*j])]
def vars21(label):
 return dict(d=[0],z=[0,1],u=[0,1,2],p=[0,1,2,7],gap=[0,1,2,5,6,7],host=[0,1,2,3,4,5,6,7])[label]
def solve(B,R,r):
 if not len(B):return np.zeros(len(r))
 return B.T@np.linalg.solve(B@R@B.T,B@r)
def score(v,g,h):
 return ((g*v).sum(axis=1)-.5*np.einsum('ni,nij,nj->n',v,h,v))
def objective(n,g,H,reg=.1,lam=32.):
 h=H.copy();ix=np.arange(D)
 # smaller absolute scales for a response to a future update
 f=lam*np.where(np.arange(147)<49,4.,1.)
 h[:,ix,ix]+=reg*H[:,ix,ix]+f[:,None]
 return g,h
def penalty():
 a=meter('train');b=meter('select');I=np.eye(D);g=a[1];H=a[2]
 rows=[];per=[]
 for scale,lam in [(.02,8.),(.1,64.),(.5,256.)]:
  _,R=objective(*a[:3],scale,lam)
  for side in [0,1]:
   for replace in [False,True]if side else [False]:
    for detail in (0,1):
     for key in ['d','z','u','p','gap','host']:
      if replace and key=='host':continue
      out=np.zeros_like(g)
      for t in range(37):
       k=int(K[G[t]]);ids=vars21(key)+([*range(8,8+k)]if detail else [])
       for j in pieces(k,[t],side):
        out[j]=solve(I[ids],R[j],g[j]+(H[j,:,4]if replace else 0))
        if replace:out[j,4]-=1.
      z=dict(side=side,swap=int(replace),detail=detail,basis=key,ridge=scale,floor=lam)
      services=pieces(0,range(37),side)
      row=z.copy()
      for label,x in [('train',a),('select',b)]:
       loss=score(out,x[1],x[2])*x[3]
       row[label]=loss.sum();row[label+'_pos']=(loss>0).sum();row[label+'_min']=loss.min()
       for t in range(37):
        j=pieces(0,[t],side)
        per.append(dict(**z,part=label,role=t,benefit=loss[j].sum()))
      rows.append(row)
 save21('sketch',rows);save21('sketch_tasks',per)
 for r in rows:
  if r['ridge']==.1 and r['basis']in ('z','p','host'):print(*(r[k]for k in ('side','swap','detail','basis')),round(r['train'],5),round(r['select'],5),r['select_pos'])
if __name__=='__main__':penalty()
