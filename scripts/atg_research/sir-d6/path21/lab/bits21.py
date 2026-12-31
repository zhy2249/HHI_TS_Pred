from twentyone import *
import numpy as np
code={'total':0,'reuse':1,'dual':2,'complete':3,'fast':4,'earlyDC':5,'delay':6}
lanes={0:[5],1:[5,11],2:[5,11,13],3:[5,9,11,13],4:[9,11],5:[9,11,13],6:[5]}
def assemble(ctrl,info):
 b=bytearray((work21/'Line21.bin').read_bytes())
 off=7168+2848+4608+7040+1584
 assert len(b)==28112
 w=ctrl[16:].reshape(48,16,16)
 assert int(ctrl[0])==int(info['feature']) and abs(w[:,:,0]).max()<=116 and abs(w[:,:,0]+2*w[:,:,1]).max()<=116
 new=w[:,:,:2].astype('i1')
 assert np.array_equal(new.astype(int),w[:,:,:2])
 b[off:off+1536]=new.tobytes()
 prefix=bytes(b[:-1152]+b[-384:])
 shape=info['kind'];kind=code.get(shape,3)
 slots=lanes[kind].copy()
 if shape in ['total','reuse','dual','complete']:slots[0]=7
 assert np.array_equal(np.where(ctrl[1:16])[0]+1,[s+j for s in slots for j in (0,1)])
 blobs=[]
 for i in slots:
  fac=16 if i<11 else 4 if i==11 else 8
  c=w[:,:,i:i+2].transpose(0,2,1).reshape(-1,16)
  z=c//fac;assert np.all(z*fac==c)and np.max(z)<=7 and np.min(z)>=-8
  blobs.append((8+z[:,::2]+16*(8+z[:,1::2])).astype('u1').tobytes())
 return prefix+b''.join(blobs)
def save(key='shared',out=work21,write=True):
 plans=tab21(key+'_plans')
 raw=np.fromfile(work21/(key+'.ctrl'),'<i2').reshape(len(plans),-1)
 table=[]
 for p,w in zip(plans,raw):
  assert p['sha']==hashlib.sha256(w.tobytes()).hexdigest()
  if p['kind']not in [*code,'rich']:continue
  c=code.get(p['kind'],3)
  b=assemble(w,p);f=out/('ctrl'+p['idx']+'.data')
  if f.exists():assert f.read_bytes()==b
  else:
   with f.open('wb')as fd:fd.write(b);fd.flush();os.fsync(fd.fileno())
  charge=45 if c not in [0,6]else 0
  table.append(dict(file=f.name,tag=p['tag'],idx=p['idx'],kind=p['kind'],feature=p['feature'],step=p['focus'],form=c,bytes=len(b),sign=charge,fixed=len(b)+17764+charge,sha=sha(f)))
 if write:save21('controls',table)
 else:assert tab21('controls')==[{k:str(v)for k,v in q.items()}for q in table]
 return table
if __name__=='__main__':save()
