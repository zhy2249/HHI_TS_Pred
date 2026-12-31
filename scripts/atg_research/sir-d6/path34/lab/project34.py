from thirtyfour import *
import numpy as np
def fetch34(part):
 z=np.fromfile(work34/(part+'.g'),'<f8').reshape(2,3,80,32,10,8)
 x=z.sum(axis=3)
 assert np.max(abs(x-x[:,:,:1]))<1e-4
 return z
def apply(z,w):
 return (w*(z[...,0,:]-.5*(z[...,2:,:]@w[...,None])[...,0])).sum(axis=(-1,-2))/np.log(2)
def project34(save=True):
 a=fetch34('train').sum(0)
 test=fetch34('select');rows=[]
 bits=[sum(int(y['bits'])for y in co.values()if y['part']=='select' and y['cfg']==k)for k in ['LB','RA']]
 for kind,ratio in [('both',.35),('teacher',0.),('truth',1.)]:
  g=a[...,1,:]+ratio*(a[...,0,:]-a[...,1,:])
  H=a[...,2:,:]
  wt=np.linalg.solve(H+30*np.eye(8),g[...,None])[...,0]
  gains=apply(test,wt)*100/np.array(bits)[:,None,None]
  proxy=(wt*(g-.5*(H@wt[...,None])[...,0])).sum((-1,-2))/np.log(2)
  for j,name in enumerate(['observation','direction','input']):
   for k in range(80):
    rows.append(dict(label=name,target=kind,feature=k,score=proxy[j,k],lb=gains[0,j,k],ra=gains[1,j,k],peak=np.max(abs(wt[j,k]))))
   if save and kind=='both':
    print(name,'top',*('%d=%.4f,%.4f'%(k,*gains[:,j,k])for k in np.argsort(-proxy[j])[:8]))
 if save:save34('screen',rows)
 assert tab34('screen')==[{k:str(v)for k,v in w.items()}for w in rows]
if __name__=='__main__':project34()
