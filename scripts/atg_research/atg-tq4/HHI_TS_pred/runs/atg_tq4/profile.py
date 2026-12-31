from gate import matrix
from blocks import *
def data(k,f='wide'):
 a=R/f/k
 assert jsonfile(a/'receipt.json')['cost']==sha(a/'costs.csv')
 x=np.loadtxt(a/'costs.csv',delimiter=',',skiprows=1)
 z=x[x[:,11]==-1];assert np.array_equal(z[:,0],np.arange(len(z))+1)
 assert len(z)==int(x[:,0].max())
 return x,z
def overlap(k,v):
 a=set()
 for w in v:
    p,x,y,l,h=map(int,w[1:6])
    for i in range(y,y+h,4):
      for j in range(x,x+l,4):
        z=(p,i,j);assert z not in a;a.add(z)
 print('Y area',16*len(a))
def report(k,x,z):
 overlap(k,z);ref,opt,o=matrix(x);b=o[:,0]
 assert (o<1.e9).all()
 pp=lambda x:np.round(100*x.sum(axis=0)/int(cat[k]['bits']),4)
 print(k,len(z),round(z[:,14].sum()),pp(z[:,14]),'pool',pp(ref-b))
 for i,f in enumerate([z[:,19]==0,z[:,19]>4,(z[:,19]>0)&(z[:,19]<4),z[:,0]>0]):
    q=(b[:,None]-o)[f];print(i,len(q),round(z[f,13].sum()),pp(q)[:5],pp(q.clip(0))[:5])
 for th in [4,8,16]:
    off=opt(x[:,13]<th)[:,0];on=opt(x[:,13]>=th);s=np.minimum(off[:,None],1+np.minimum(on,on[:,0:1]))
    print(th,pp(b[:,None]-s))
if __name__=='__main__':
 for k in keys:
    if (R/'wide'/k/'receipt.json').exists():report(k,*data(k))
