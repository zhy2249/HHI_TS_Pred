from twentyfive import *
import numpy as np,math
def tab(part,id,m):
 d=np.fromfile(work25/f'{part}{id}_{m}.moment','<f8')
 assert len(d)==112+112**2+6
 r=tab25('bank_'+part);z={x['i']:x for x in tab25('stem_'+part)}
 assert all(v['digest']==z[v['i']]['digest']for v in r)
 assert sum(int(v['n'])for v in r)==int(d[-6])
 H=d[112:-6].reshape(112,112)
 return H+np.tril(H,-1).T,d[:112],100/math.log(2)/sum(int(co[v['i']]['bits'])for v in r)
def project(H,g,width,span):
 G=g.copy();Q=H+np.diag(.04*H.diagonal()+np.repeat([100.,600.],56))
 on=[];w=np.zeros_like(g);mask=np.zeros(112,bool);mask[:span]=True;mask[56:56+span]=True
 for k in range(width):
  if on:
   L=Q[on];v=np.linalg.solve(L[:,on],L)
   a=G-L.T@w[on];b=Q.diagonal()-(v*L).sum(0)
  else:a=G;b=Q.diagonal()
  j=int(np.argmax(np.where(mask,np.maximum(0,a)**2/np.maximum(1.e-7,b),-1)))
  mask[j]=False;on.append(j)
  while on:
   w[on]=np.linalg.solve(Q[np.ix_(on,on)],g[on])
   if np.min(w[on])>=0:break
   t=on.pop(int(np.argmin(w[on])));w[t]=0
 return w
def run(save=True):
 info=[];bank=[]
 for id in [6,9,14,17,21]:
  for kind in range(4 if id==21 else 1):
   t,g,a=tab('train',id,kind);v,h,b=tab('select',id,kind)
   for n in (1,4,8,16):
    w=project(t,g,n,16 if id==6 else 32 if id in (9,14)else 56)
    ix=np.flatnonzero(w)
    y=np.zeros((16,2),dtype='<i2')
    # z -> c*z in sixteenths, giving gain of 355/8192 * c^2
    adc=np.rint(16*np.sqrt(w[ix]*(1<<13)/355)).clip(0,127)
    y[:len(ix),0]=ix;y[:len(ix),1]=adc
    m=np.zeros_like(w);m[ix]=adc**2*(355/2**21)
    rec=dict(idx=len(bank),id=id,mode=kind,n=n,train=a*(g@m-.5*m@t@m),dev=b*(h@m-.5*m@v@m),max=w.max(),sel=' '.join(map(str,ix)))
    info.append(rec);bank.append(y)
    if n in (4,16)and save:print(id,kind,n,round(rec['train'],6),round(rec['dev'],6),rec['sel'][:50])
 if save:
  save25('feedback',info)
  with (work25/'motion.i16').open('wb')as f:f.write(np.asarray(bank,'<i2').tobytes());f.flush();os.fsync(f.fileno())
 return info,bank
if __name__=='__main__':run()
