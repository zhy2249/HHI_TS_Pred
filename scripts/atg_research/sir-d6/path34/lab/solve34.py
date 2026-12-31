from project34 import *
from pack24 import deposit
indices=[59,61,65,27,29,50,56,51,54,55,48,62]
stops=[0,16,32,64,96,128,144,160,176,192,208,224,240]
def systems(part,j):
 v=fetch34(part)[:,j]
 typed=np.concatenate([v[:,h,:b-a]for h,a,b in zip(indices,stops,stops[1:])],axis=1)
 H=np.memmap(work34/(part+'.cross'),mode='r',dtype='d',shape=(2,240,240,3,8,8))
 x=[]
 for k in range(2):
  u=H[k,:,:,j].astype(np.float64);diag=np.arange(240)
  u[diag,diag]=typed[k,:,2:]
  r=np.tril_indices(240,-1);u[r[1],r[0]]=u[r[0],r[1]].transpose(0,2,1)
  z=u.transpose(0,2,1,3).reshape(1920,1920)
  x.append(((z+z.T)*.5,typed[k,:,0,:].flatten(),typed[k,:,1,:].flatten()))
 return x
def discrete(A,g,w,limit,delta):
 q=np.clip(np.rint(w/delta),-limit,limit-1);r=g/delta-A@q
 for it in range(8):
  edits=0
  for i in range(w.size):
   u=min(limit-1,max(-limit,round(q[i]+r[i]/A[i,i])))-q[i]
   if u:r-=A[i]*u;q[i]+=u;edits+=1
  if not edits:break
 return q
def run(save=True):
 rows=[];bank=[]
 bits=[sum(int(y['bits'])for y in co.values()if y['part']=='select' and y['cfg']==k)for k in ['LB','RA']]
 for j in range(3):
  A,Y,T=[a+b for a,b in zip(*systems('train',j))]
  groups=systems('select',j)
  A+=np.eye(1920)*35.
  assert np.isfinite(np.linalg.cholesky(A)).all()
  for n in (2,5,8,12):
   d=stops[n]*8;J=A[:d,:d].copy()
   for label,ratio in [('both',.35),('teacher',0.),('true',1.)]:
    if n not in (12,)and label!='both':continue
    g=T[:d]+ratio*(Y[:d]-T[:d]);w=np.linalg.solve(J,g)
    for limit,s in [(0,0),(128,1),(8,1),(8,2),(8,4)]:
     step=np.log(2)*s/64
     if limit:
      q=discrete(J,g,w,limit,step)
      b=q*step
     else:b=w
     earned=lambda H,t: b@(t[:d]-.5*H[:d,:d]@b)/np.log(2)
     lb,ra=[earned(H,y)*100/bs for (H,y,z),bs in zip(groups,bits)]
     name='OZX'[j]+str(n)+label[0]+str(limit)+'s'+str(s)
     rows.append(dict(label=name,kind=j,n=n,training=label,limit=limit,step=s,train=earned(J,g),lb=lb,ra=ra,maxabs=max(abs(b)),stored=(int(d if limit==128 else d//2)if limit else 0)))
     if limit and label=='both' and n in (5,12)and s==1:
      card=dict(label=name,kind=j,n=n,precision=4 if limit==8 else 8,step=s)
      raw=np.zeros(1920,dtype=np.int8);raw[:d]=q
      bank.append((card,raw.tobytes()))
     if save and n==12 and label=='both':print(name,round(lb,5),round(ra,5),flush=True)
 y=b''.join(z for v,z in bank);f=work34/'code.i8'
 if save:save34('fit',rows);save34('arms',[v for v,z in bank]);deposit(f,y)
 assert f.read_bytes()==y
 assert tab34('fit')==[{k:str(v)for k,v in r.items()}for r in rows]
if __name__=='__main__':run()
