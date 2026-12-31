from split21 import *
den=np.array([1,32,16,8,64,64,8,512]+[16]*30)
def write(key,proposals):
 tr=meter('train');dev=meter('select');rows=[];details=[];data=bytearray()
 for i,(tag,opt)in enumerate(proposals):
  if type(opt)==tuple:
   k,focus,who,swap,ridge,lam=opt
   assign={'read':[0],'write':[1],'both':[0,1]}
   z=None if focus=='none'else 'full'if focus=='full'else partition(tr,k,assign[focus],swap,ridge,lam)
   v=project(tr,k,who,z,swap,ridge,lam)
  else:v=opt
  q=np.rint(v*65536/den).astype('<i4');v=q*den/65536.
  cost=score(v,dev[1],dev[2])*dev[3]
  rows.append(dict(tag=tag,idx=i,read=cost[:49].sum(),write=cost[49:].sum(),low=cost.min(),nz=(q!=0).sum(),peak=int(np.max(abs(q))),hash=hashlib.sha256(q.tobytes()).hexdigest()))
  data.extend(q.tobytes())
  for j in range(147):
   if np.any(q[j]):details.append(dict(tag=tag,idx=i,target=j,**{'k'+str(r):int(a)for r,a in enumerate(q[j])}))
 with (work21/(key+'.int')).open('wb')as h:h.write(data);h.flush();os.fsync(h.fileno())
 save21(key+'_plans',rows);save21(key+'_active',details)
def plans():
 out=[]
 for k in ('u','p'):
  for mask in ('none','write','read','both','full'):
   for who in ([[0],[1],[0,1]] if k=='u' else [[1],[0,1]]):out.append((k+'_'+mask+'_'+''.join(map(str,who)),(k,mask,who,False,.1,64.)))
 for m in ('none','write','full'):
  out.append(('early_'+m,('p',m,[1],True,.02,8.)))
  out.append(('late_'+m,('host',m,[1],False,.1,64.)))
 return out
if __name__=='__main__':write('grid',plans())
