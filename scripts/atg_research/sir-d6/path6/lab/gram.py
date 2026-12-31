from six import *
import numpy as np
from math import log
groups=['ctx','task','family','post8','prior8']
sets={'base':[0],'host':[1],'added':[2],'paired':[1,2],'contrast':[0,1,2],'trend':[3],'both':[0,1,2,3],'all':[0,1,2,3,4,5],'current':[4],'change':[5]}
def gram(part):
 x=np.loadtxt(tb/('lag_'+part+'.csv'),delimiter=',',skiprows=1,dtype=float)
 n=x.shape[0]//(22*38);assert n==dict(train=77,select=25)[part]
 m=x.reshape(n,22,38,-1);ids=m[:,0,0,0].astype(int).astype(str)
 assert all(co[i]['part']==part for i in ids)
 G=m[:,:,:,6:12]
 H=np.zeros((*G.shape,6))
 for i in range(6):
  for j in range(i+1):H[:,:,:,i,j]=H[:,:,:,j,i]=m[:,:,:,12+i*(i+1)//2+j]
 return G,H,ids,[(groups[int(b)],int(c))for b,c in m[0,:,0,2:4]]
def test():
 g0,h0,_,tr=gram('train')
 g,h,ids,de=gram('select');assert tr==de
 wt=np.zeros((2,len(ids)))
 for ci,c in enumerate(('LB','RA')):
  seq=by([i for i in ids if co[i]['cfg']==c],lambda i:co[i]['seq'])
  for v in seq.values():
   for i in v:wt[ci,list(ids).index(i)]=100/len(seq)/len(v)/int(co[i]['bits'])/log(2.)
 for inv in [False,True]:
  rows=[];estimates=[]
  for key,slots in sets.items():
   a=g0.sum(0);b=h0.sum(0)
   if not inv:a=a.sum(1,keepdims=True);b=b.sum(1,keepdims=True)
   av=a[...,slots];bv=b[...,slots,:][...,slots]
   reg=48
   sol=np.linalg.solve(bv+reg*np.eye(len(slots)),av[...,None])[...,0]
   v=np.zeros_like(a);v[...,slots]=np.clip(sol,-3,3)
   benefit=np.sum(g*v,axis=-1)-.5*np.einsum('nbrij,bri,brj->nbr',h,v,v)
   overall=wt@benefit.sum(-1)
   for k,(grp,clock)in enumerate(de):
    row=dict(fit=key,span=grp,clock=clock,LB=overall[0,k],RA=overall[1,k])
    row.update(avg=.5*(overall[0,k]+overall[1,k]),bank=k);rows.append(row)
    for j in range(a.shape[1]):estimates.append(dict(fit=key,bank=k,span=grp,clock=clock,task=j,**{'a'+str(i):v[k,j,i]for i in range(6)}))
  title='split'if inv else 'flat'
  export(title+'_summary',rows);export(title+'_readout',estimates)
  print(title)
  for k,ls in by(rows,lambda q:q['fit']).items():
   q=max(ls,key=lambda q:q['avg'])
   print(k,q['span'],q['clock'],*[round(q[a],5)for a in ('LB','RA')])
if __name__=='__main__':test()
