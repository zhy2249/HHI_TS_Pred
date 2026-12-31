from thirtyfour import *
import numpy as np
def data(part):
 z=tab34('coordinate_'+part);m=[co[a['i']]for a in z];bits=np.array([int(t['bits'])for t in m])
 x=np.fromfile(work34/(part+'.slots'),'<f8').reshape(len(z),8,80,32,4)
 assert (np.sum(x[...,3],axis=(1,3))==np.array([[int(y['n'])]for y in z])).all()
 return x,m,bits
def split(m):
 scenes=sorted(set(x['seq']for x in m));return np.array([scenes.index(x['seq'])%5 for x in m])
def balanced(m,bits,config):
 w=np.array([1/sum(t['cfg']==config and t['seq']==r['seq']for t in m) if r['cfg']==config else 0.for r in m])
 return w/w.sum()/bits*100
def solve34(save=True):
 x,m,bits=data('train');s=split(m);y,ms,nb=data('select')
 def weight(t,scale):
  target=(t[...,0]*scale+t[...,1]*(1-scale));h=t[...,2]
  return target/(h+55.)
 def fee(w,obs):
  return ((obs[...,0]-.5*obs[...,2]*w)*w).sum(axis=-1)/np.log(2)
 rows=[]
 for scale in (1.,.4,0.):
  pred=np.zeros(x.shape[:-2])
  for k in range(5):
   u=weight(x[s!=k].sum(0),scale);pred[s==k]=fee(u,x[s==k])
  v=fee(weight(x.sum(0),scale),y)
  for g in ['all','sig','first','upper']:
   l={'all':slice(0,8),'sig':slice(0,1),'first':slice(1,2),'upper':slice(2,8)}[g]
   A,B=[balanced(m,bits,c)@pred[:,l,:].sum(1)for c in ('LB','RA')]
   U,V=[balanced(ms,nb,c)@v[:,l,:].sum(1)for c in ('LB','RA')]
   for i in range(80):
    rows.append(dict(group=g,truth=scale,feature=i,lb=A[i],ra=B[i],mean=(A[i]+B[i])/2,devLB=U[i],devRA=V[i]))
   if g=='all' and save:print(scale,' '.join('%d=%d/%d'%(i,round(A[i]*1e4),round(B[i]*1e4))for i in np.argsort(-A-B)[:17]))
 if save:save34('axis',rows)
 assert tab34('axis')==[{k:str(v)for k,v in r.items()}for r in rows]
if __name__=='__main__':solve34()
