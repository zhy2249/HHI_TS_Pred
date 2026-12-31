from rank24 import *
L2=math.log(2.)
def basis(key):
 v=np.zeros(D);v[2]=-2
 if key in ('sum','end','split'):
  v[3]=-L2/2;v[8]=-6*L2/16
 if key=='end':v[5]=-4*L2/16
 if key=='split':v[4]=-L2/8
 return v
def fit(t,cols,key='sum',value=None,reg=.001,prior=80.):
 a,b=t[:2];z=basis(key);c=len(cols)
 M=np.zeros((c+8,c+8));d=np.zeros(c+8)
 r=np.zeros((8,D,c+8))
 for j in range(1,8):
  T=r[j]
  T[cols,np.arange(c)]=1;T[0,c+j-1]=1;T[:,-1]=z
  M+=T.T@a[j]@T;d+=T.T@b[j]
 L=prior+reg*M.diagonal()
 L[-1]=.1*M[-1,-1]**.5+1
 M+=np.diag(L)
 if value==None:x=np.linalg.solve(M,d)
 else:x=np.r_[np.linalg.solve(M[:-1,:-1],d[:-1]-M[:-1,-1]*value),value]
 return r@x,x
def estimate(save=True):
 t=load24('train');b=load24('select');rows=[];we=[]
 for src in ('full','signal','geometry','cheap','thin','direct','recent'):
  for key in ('raw','sum','end','split'):
   for value in (None,0.,1/32,1/16):
    z,x=fit(t,sets[src],key,value)
    gain=metric(b,z)
    rows.append(dict(id=len(rows),source=src,key=key,policy='fit'if value is None else str(value),theta=x[-1],n=len(sets[src]),train=sum(metric(t,z)),dev=sum(gain),low=sum(gain[1:3]),high=sum(gain[3:])))
    we.append(x)
    if key=='sum'and value in [None,1/16]and save:print(src,value,round(x[-1],5),round(sum(metric(t,z)),6),round(sum(gain),6))
 if save:save24('common',rows)
 return rows,we
if __name__=='__main__':estimate()
