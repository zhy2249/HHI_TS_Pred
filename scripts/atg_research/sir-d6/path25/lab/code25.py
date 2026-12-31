from law25 import *
def constrained(m,cols,alpha=.12,temp=-.5,form=0,reg=.0008,prior=24.):
 h,y,c,scale=m
 n=len(cols)
 z=np.zeros((6,64,2*n));e=np.zeros((6,64));e[:,56]=temp
 for j in range(6):
  k=float(j)if form==0 else [0.,1.,2.,3.,4.,6.][j] if form==1 else float(min(3,j))
  z[j,cols,:n]=np.eye(n);z[j,cols,n:]=np.eye(n)*k
 f=y[:,0]+alpha*y[:,1]-(h@e[:,:,None])[:,:,0]
 a=np.einsum('tji,tjk->ik',z,h@z);b=np.einsum('tji,tj->i',z,f)
 x=np.linalg.solve(a+np.diag(prior+reg*a.diagonal()),b)
 return z@x+e,x
def generate(save=True):
 train,dev=load('train'),load('select');rows=[];bank=[]
 heads={'entry':list(range(16)),'recent':list(range(32)),'wide':list(range(56)),'hot':[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46,47],'plain':[0,1,2,3,4,5,6,8,9,10,11,12,13,14,16,20,21,22,25,27,28,29]}
 for key,cols in heads.items():
  for alpha in [0.,.5,1.]:
   for temp in [-.5] + ([0.,-.25,-.375,-.625]if alpha==1. and key in ('entry','recent','wide')else[]):
    p,x=constrained(train,cols,alpha,temp)
    item=np.zeros((2,64),float);item[:,cols]=x.reshape(2,-1)
    for precision in (6,4)if key=='recent'and alpha==1. and temp==-.5 else (6,):
     fact=(1<<precision)*128/math.log(2)
     code=np.rint(item*fact).astype(int)
     qlog=round(temp*2*128/math.log(2))
     assert abs(code).max()<=32767,(key,alpha,temp,abs(code).max())
     approx=(code[0,:]+np.arange(6)[:,None]*code[1,:])/fact;approx[:,56]+=qlog*math.log(2)/256
     val=objective(dev,approx)
     rows.append(dict(id=len(rows),key=key,alpha=alpha,temp=temp,quant=precision,gamma=qlog,fit=objective(train,p).sum(),dev=sum(val),first=val[0],tail=sum(val[1:]),lo=code.min(),hi=code.max()))
     bank.append(np.r_[code.ravel(),qlog,precision])
 if save:
  save25("law",rows)
  f=work25/'pool.i16'
  with f.open('wb')as x:x.write(np.array(bank,'<i2').tobytes());x.flush();os.fsync(x.fileno())
  for r in rows:print(r['id'],r['key'],r['alpha'],r['temp'],round(r['dev'],5))
 return rows,bank
if __name__=='__main__':generate()
