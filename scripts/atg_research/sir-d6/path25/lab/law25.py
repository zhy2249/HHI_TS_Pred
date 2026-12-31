from stem25 import *
def plane(m,cols,raw,alpha=.12,prior=24.,ridge=.0008,form=0,target=0,stat='all'):
 H,y,c,scale=m
 n=len(cols);s=len(raw)
 p=n*2+s*(6 if stat=='all'else 1)
 Z=np.zeros((6,64,p))
 for i in range(6):
  Z[i,cols,:n]=np.eye(n)
  d=float(i)
  if form==1:d=[0.,1.,2.,3.,4.,6.][i]
  if form==2:d=np.sqrt(i+1)-1.
  if form==3:d=min(1,i)
  Z[i,cols,n:n*2]=np.eye(n)*d
  j=2*n+(s*i if stat=='all'else 0)
  Z[i,raw,j:j+s]=np.eye(s)
 f=(y[:,target]+alpha*y[:,1])
 if target==0:f=f
 K=np.einsum('tji,tjk->ik',Z,H@Z)
 b=np.einsum('tji,tj->i',Z,f)
 D=K+np.diag(prior+ridge*K.diagonal())
 w=np.linalg.solve(D,b);fit=Z@w
 return fit,w
forms={**plans(),'latent':[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,*range(32,48)],'phys':list(range(32))+list(range(48,56)),'allpre':list(range(16))+list(range(48,56))}
def select(save=True):
 t=load('train');v=load('select');info=[];weights=[]
 for name,col in forms.items():
  for sta,raw in [('all',[56,57]),('all',[56]),('any',[56]),('any',[56,57]),('all',[56,57,60,61])]:
   for form in ([0,1,2]if name in ('entry','recent','wide')and len(raw)==2 and sta=='all'else[0]):
    z,w=plane(t,col,raw,form=form,stat=sta)
    a=objective(t,z);b=objective(v,z);info.append(dict(id=len(info),head=name,fields=len(col),conditioning=len(raw),style=sta,form=form,fit=sum(a),dev=sum(b),first=b[0],tail=sum(b[1:])))
    weights.append((z,w))
    if save and form==0 and name in ['recent','entry','wide','latent','allpre']:print(name,sta,len(raw),round(sum(a),5),round(sum(b),5))
 if save:save25('affine',info)
 return info,weights
if __name__=='__main__':select()
