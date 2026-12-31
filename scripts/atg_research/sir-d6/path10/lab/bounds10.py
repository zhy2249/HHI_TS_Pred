from ten import *
import numpy as np
models={'Scale4':('V2',0xD65A),'Scale8':('V8',0xD68A)}
def nibbles(x):return np.stack((x&15,x>>4),axis=1).astype(int).reshape(-1)
def bound(name):
 tag=models[name][0]
 blob=(work10/(tag+'.dat')).read_bytes();base=3056;n=base*(16 if name=='Scale8' else 8)
 exp=nibbles(np.frombuffer(blob,np.uint8,count=base//2))
 assert max(exp)<=7
 a=np.frombuffer(blob,np.uint8,count=n,offset=base//2)
 W=(a.view(np.int8).astype(int) if name=='Scale8'else nibbles(a)-7).reshape(base,16)
 W=W*(1<<exp)[:,None]
 lift=blob[-(4224+2304):-2304];l=nibbles(np.frombuffer(lift,np.uint8,count=128))
 assert max(l)<=7
 z=np.frombuffer(lift,np.int8,offset=128).astype(int).reshape(256,16)*(1<<l)[:,None]
 gain=np.frombuffer(blob,np.int8,offset=len(blob)-2304).reshape(144,16).astype(int)
 write=np.frombuffer(blob,np.uint8,count=34912,offset=base//2+n+16)
 assert (write>>4).max()<15 and np.max(abs(gain))<=96
 Z=abs(z).reshape(16,16,16).max(1).sum(0)
 m=(3*Z+3)//4
 t=abs(W[:1536]).reshape(24,64,16).max(1)
 B=np.stack([t[:6].sum(0)+t[6+i*6:12+i*6].sum(0)+(m if i==0 else 0)for i in range(3)]).max(0)
 R=abs(W[1536:2960]).max(0)+abs(W[2960:3008]).max(0)+abs(W[3008:3040]).max(0)+abs(W[3040:3056]).max(0)
 D=R+(23*m+511)//512+(23*16*abs(gain[96:]).max(0)+255)//256
 assert Z.max()<32768 and (16128+B).max()<32768 and D.max()<32768 and ((16128+B)*D).sum()<2**31
 return dict(model=name,bytes=len(blob),node=Z.max(),input=B.max(),direction=D.max(),dot=((16128+B)*D).sum(),maxupdate=1016+15000+1536,delta=32256)
if __name__=='__main__':
 rows=[bound(k)for k in models];print(rows);save10('bounds',rows)
