from twentyfive import *
import numpy as np,math
def readgeo(part):
 a=np.fromfile(work25/(part+'.geo'),'<f8').reshape(8,-1)
 assert a.shape==(8,25928)
 h=a[:,:25600].reshape(-1,160,160);h=h+np.tril(h,-1).transpose(0,2,1)
 l=a[:,25600:25760];g=a[:,25760:25920];c=a[:,-8:]
 b={v['i']:v for v in tab25('sample_'+part)}
 assert all(b[v['i']]['digest']==v['digest'] and b[v['i']]['events']==v['n'] for v in tab25('geom_'+part))
 assert c[:,3].sum()==sum(int(v['events']) for v in b.values())
 return h,l,g,c,100./math.log(2.)/sum(int(co[i]['bits']) for i in b)
def value(m,w):
 H,l,g,c,s=m
 z=(H@w[:,:,None])[:,:,0]
 e=((w*g).sum(1)-c[:,1])*s
 f=(.5*(z*w).sum(1)-(l*w).sum(1)+.5*c[:,0])*s
 return e,f,e-f
def fit(m,i,eta=.12,reg=.001,offset=45.):
 h,l,g,c,s=m;r=np.zeros_like(l)
 d=np.array(i,int)
 H=h[:,d[:,None],d];j=np.arange(len(i));H[:,j,j]+=reg*H.diagonal(axis1=1,axis2=2)+offset
 r[:,i]=np.linalg.solve(H,(l[:,i]+eta*g[:,i])[:,:,None])[:,:,0]
 return r
def variants():
 Z=list(range(16,32));X=list(range(32,48));F=list(range(112,128));H=list(range(48,64))
 ctl=[0,1,2,3,4,5,6,7,8,9,10,11,12,13]
 obs=[0,2,3,5,6,8,10]
 simple=[0,2,3,5]
 extra=list(range(144,160))
 full=list(range(160))
 joint=Z+list(range(80,112))
 spread=[140,141,142]
 P=ctl+extra
 return dict(basic=ctl,zero=simple,prev=ctl+H,only=P,whole=ctl+Z,start=ctl+X,live=ctl+F,latent=P+Z,both=P+Z+H,proj=P+joint,plate=P+joint+spread,ground=P+F+joint+spread,joint=ctl+joint,all=full,stage=ctl+[136,137,138,139],step=ctl+[136,137,138,139]+Z,closed=ctl+list(range(128,140)),event=simple+Z,entry=obs+Z,first=obs+X,stage_entry=obs+Z+[136],orient=obs+Z+[140],sharp=obs+Z+spread,axis=obs+joint+[140],mark=obs+Z+[140,142],minimal=[0,3,5]+Z,latent_only=[0]+Z,raw_basis=[0,1,2,5,6,10]+Z,raw_joint=[0,1,2,5,6,10,12,13]+Z+list(range(80,96))+spread)
def analyze(save=True):
 tr=readgeo('train');dv=readgeo('select')
 out=[]
 for name,idx in variants().items():
  for alpha in [0.,.12,.48]:
   w=fit(tr,idx,alpha)
   a=value(tr,w);b=value(dv,w)
   r=dict(name=name,eta=alpha,n=len(idx),fit=sum(a[2]),test=sum(b[2]),g=sum(b[0]),lost=sum(b[1]),sig=b[2][0],one=b[2][1],tail=sum(b[2][2:]),worst=min(b[2]))
   out.append(r)
   if alpha==.12 and save:print(name,*[round(r[k],5)for k in ('fit','test','sig','one','tail')])
 if save:save25('geo_fit',out)
 else:
  for r,z in zip(tab25('geo_fit'),out,strict=True):
   for k,v in z.items():assert str(v)==r[k]or abs(v-float(r[k]))<1.e-8
 return out
if __name__=='__main__':analyze()
