from twentyfour import *
import numpy as np,math
from linear24 import load24
def loadp(part):
 raw=np.fromfile(work24/(part+'.plane'),'<f8').reshape(48,-1);assert raw.shape==(48,16903)
 r=tab24('plane_'+part);assert r==[dict(i=q['i'],digest=q['digest'])for q in tab24('gram_'+part)]
 H=raw[:,:128**2].reshape(48,128,128)
 H=H+np.tril(H,-1).transpose(0,2,1)
 a=raw[:,128**2:-7].reshape(48,4,128);b=raw[:,-7:-1].reshape(48,2,3)
 c=raw[:,-1]
 assert c.sum()==sum(int(r['active'])for r in tab23('mom_'+part))
 return H,a[:,0],a[:,1:],b,c,100/math.log(2)/sum(int(co[q['i']]['bits'])for q in r)
def setupraw():
 m=np.fromfile(work23/'core42P.bin','u1')
 t=2304+4096+2848+3072+7040
 q=(m[t:t+48][:,None]>>np.array([0,4])&15).reshape(-1)
 return m[t+48:t+48+1536].view('i1').astype(int).reshape(96,16)<<q[:,None]
def solve(m,kind,fields,alpha=0.,reg=.001,prior=.00002):
 h,g,y,b,n,c=m;start=setupraw()
 ids=np.concatenate([a*16+np.arange(16)for a in fields]);A=h[:,ids,:][:,:,ids].copy()
 L=A.diagonal(axis1=1,axis2=2).copy()
 P=reg*L+prior
 k=np.arange(len(ids))
 A[:,k,k]+=P
 tau=np.zeros((48,len(ids)))
 tau[:,:16]=start[:48]
 d=y[:,kind,ids]+alpha*g[:,ids]+tau*P
 out=np.zeros_like(g)
 out[:,ids]=np.linalg.solve(A,d[:,:,None])[:,:,0]
 return out
def metric(m,kind,w):
 h,g,y,b,n,c=m
 lin=(np.sum(g*w,axis=1)-b[:,1,kind])*c
 dist=(b[:,0,kind]-2*np.sum(y[:,kind,:]*w,axis=1)+np.einsum('ti,tij,tj->t',w,h,w))*c*.5
 return lin,dist,lin-dist
def run(save=True):
 tr=loadp('train');dv=loadp('select')
 signals=['0','01','02','03','07','012','013','017','016','0123','0127','0137','0124','0123467','01234567']
 a=[];vals=[]
 for kind in range(3):
  for key in signals:
   for mix in (0.,.25,.7)if key in ('01','012','013','017','0123','0127','01234567')else (0.,):
    w=solve(tr,kind,list(map(int,key)),mix)
    v=metric(tr,kind,w);s=metric(dv,kind,w)
    a.append(dict(index=len(a),kind=kind,fields=key,alpha=mix,fit=sum(v[2]),cost=sum(s[2]),lin=sum(s[0]),bias=sum(s[1]),coeff=sum(s[2][j]for j in [13,14,15,16,31]),sig=s[2][31],lo=w.min(),hi=w.max()))
    vals.append(w)
 if save:
  save24('plane_fits',a)
  for k in range(3):
   for r in [z for z in a if z['kind']==k and z['fields']in ('0','01','012','013','0123','01234567')and not z['alpha']]:
    print(k,r['fields'],*[round(r[n],5)for n in ('fit','cost','lin','bias','coeff')])
 return a,vals
if __name__=='__main__':run()
