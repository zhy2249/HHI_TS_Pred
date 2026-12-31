from twentyfour import *
import numpy as np,math
D=128
def load24(part):
 m=np.fromfile(work24/(part+'.gram'),'<f8').reshape(8,-1)
 a=tab24('gram_'+part)
 assert {q['i']for q in a}=={i for i,z in co.items()if z['part']==part}
 if part=='select':
  b={q['i']:q for q in tab23('cross_select')if q['id']=='42'and q['pack']==q['period']==q['mean']=='1' and q['base']=='0'}
  assert all(q['digest']==b[q['i']]['digest']for q in a)
 assert sum(int(q['n'])for q in a)==m[:,-1].sum()
 H=m[:,:D*D].reshape(8,D,D);H=H+np.tril(H,-1).transpose(0,2,1)
 g,u,c=m[:,D*D:-1].reshape(8,3,D).transpose(1,0,2)
 den=100/math.log(2)/sum(int(x['bits'])for x in a)
 return H,g,u,c,m[:,-1],den
def metric(s,x,replacing=False):
 h,g,u,c,n,d=s
 q=(g+u*int(replacing))*x
 return d*(q.sum(1)-.5*np.einsum('ai,aij,aj->a',x,h,x)-c[:,0]*int(replacing))
def model(data,subset,regular=.001,count=80.,target=False):
 H,g,u,c,n,d=data;x=np.zeros((8,D));S=list(subset)
 for j in range(8):
  z=H[j][np.ix_(S,S)];y=g[j,S]+u[j,S]*int(target)
  M=z+np.diag(regular*z.diagonal()+count)
  x[j,S]=np.linalg.solve(M,y)
 return x
def ranges():
 return dict(S=[0,1,2,3,4,5,7,12,13,14,15],current=list(range(16)),shared=list(range(16,32)),history=list(range(32,48)),node=list(range(48,64)),prior=list(range(64,72)),position=list(range(72,80)),cover=list(range(80,88)),density=list(range(88,96)),edges=list(range(96,104)),branch=list(range(104,112)),state=list(range(112,120)),mix=list(range(120,128)))
def analyze(save=True):
 t=load24('train');v=load24('select')
 candidates=ranges()
 S=candidates['S']
 power=[0,1,2,3,4,5,6,7,9,12,13,14,15]
 candidates.update(base=S+[64,65,66,67,68],carrier=S+list(range(16,32)),both=S+list(range(16,48)),allpath=S+list(range(16,128)),full=list(range(128)),open=power+list(range(16,128)),fields=list(range(64,128)),simple=[0]+list(range(72,120)),cheap=[0,64,65,69,70,71]+list(range(80,120)),none=[])
 vals=[];raw=[]
 for k,p in candidates.items():
  for kind in (0,1):
   x=model(t,p,target=kind)
   y=metric(v,x,kind)
   z=metric(t,x,kind)
   vals.append(dict(key=k,target=kind,variables=len(p),train=sum(z),dev=sum(y),sig=y[0],rest=sum(y[1:]),**{'s'+str(j):y[j]for j in range(1,8)}))
   if save:print(k,kind,*[round(u,5)for u in [sum(z),sum(y),y[0],sum(y[1:])]])
 for k,ds in [('train',t),('select',v)]:
  h,g,u,c,n,p=ds
  for j in range(8):
   raw.append(dict(part=k,stage=j,n=int(n[j]),truth=int(c[j,6]),current=c[j,3]*p*math.log(2),prior=c[j,4]*p*math.log(2),actual=c[j,5]*p*math.log(2),energy=.5*c[j,2]*p))
 for k,z in [('linear',vals),('usage',raw)]:
  if save:save24(k,z)
  else:
   for q,v in zip(z,tab24(k),strict=True):
    for a,b in q.items():assert v[a]==str(b)or abs(float(v[a])-float(b))<1e-8
if __name__=='__main__':analyze()
