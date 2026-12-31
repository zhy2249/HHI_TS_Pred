from dataset26 import *
def measure(part):
 a,coef=dataset(part)
 x,h,d,b,p,der=data(a)
 # last column is true logistic likelihood gradient. Two measures, seven broad classes; direct signs have no dot product.
 groups=a['g'];assert np.all(groups!=1)
 A=np.zeros((3,2,7,256,256));X=np.zeros((3,2,49,256,5))
 B=np.zeros((2,49,5,5));C=np.zeros((2,49,3),int)
 for task in sorted(set(a['r'])):
  mask=np.flatnonzero(a['r']==task)
  g=int(groups[mask[0]]);assert all(groups[mask]==g)
  for k in range(2):
   ix=mask[coef[a['src'][mask],k]>0]
   for i in range(0,len(ix),4096):
    obs=ix[i:i+4096];pr=p[obs]
    w=coef[a['src'][obs],k]*pr*(1-pr)/math.log(2.)
    u=np.sqrt(w)*der[obs]
    v=(pr-a['y'][obs])/np.maximum(pr*(1-pr),1.e-9)
    aux=np.column_stack((b[obs]*u[:,None],np.sqrt(w)*v))
    B[k,task]+=aux.T@aux
    C[k,task]+=np.array([len(obs),len(obs)*(g+1),np.sum(u==0)])
    for layer,values in enumerate((x[obs]+h[obs],x[obs],h[obs])):
     v=((u[:,None]*values)[:,:,None]*d[obs,None,:]).reshape(-1,256)
     A[layer,k,g]+=v.T@v;X[layer,k,task]+=v.T@aux
 assert C[:,:,0].sum()==len(a)
 out=work26/(part+'.gram')
 with out.open('wb')as f:np.savez(f,A=A,X=X,B=B,C=C);f.flush();os.fsync(f.fileno())
 print(part,sha(out),A.shape,C[:,:,0].sum(1),flush=True)
if __name__=='__main__':
 for part in ['select','train']:measure(part)
