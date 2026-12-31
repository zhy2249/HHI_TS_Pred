from factor18 import *
def unpack(a,b=7):
 return split4(a,b).astype(np.int64)
def check(m):
 v=m['code']=='v';p=np.fromfile(work18/(m['name']+'.bin'),'u1')
 if v:
  a=p[:3072].view('<u2')
  Y=unpack(p[3072:7168].reshape(-1,8))[a&1023]*(1<<(a>>10).astype(int))[:,None]
 else:Y=p[1536:5632].view('i1').reshape(-1,16)[p[:1536]].astype(int)*8
 h=p[int(m['inputlen']):]
 addr=h[:2848].view('<u2');r=h[2848:7456].reshape(384,12)
 read=unpack(r[:,:8])[addr&511]*(1<<((addr>>9).astype(int)&15))[:,None]
 ctrl=unpack(r[:,8:])
 assert np.max(abs(ctrl))<=7
 codes=h[7456+384+6144:7456+384+6144+512].reshape(16,2,16)
 x=h[7456+7040:]
 assert len(x)==1584+3072+2176+1152
 extra=x[48:1584].view('i1').reshape(96,16).astype(int)*(1<<unpack(x[:48].reshape(1,-1),0).reshape(-1,1))
 L=x[1584+3072:-1152]
 lift=unpack(L[128:].reshape(256,8))*(1<<unpack(L[:128].reshape(1,-1),0).reshape(-1,1))
 motion=unpack(x[-1152:].reshape(144,8),8)*13
 z0=abs(lift).reshape(16,16,16).max(1).sum(0)
 z=(3*z0+2)//4
 rel=(z*1472+16384)//32768
 extraBound=sum(abs(w).max(0)for w in (extra[:48],extra[48:80],extra[80:]))
 shift=(abs(motion[96:]).max(0)*16*2944+16384)//32768
 bound=abs(read).max(0)+extraBound+shift+rel
 key=abs(Y).reshape(24,64,16).max(1)
 zz=key[:6].sum(0)+key[6:].reshape(3,6,16).sum(1)+np.stack([z,z*0,z*0])
 xx=zz.max(0)+16128
 score=int(xx@bound)
 assert max(z0.max(),xx.max()+8,bound.max())<32768 and score+8192<2**31
 count=4 if m['name']=='Wave18'else 8
 return dict(label=m['name'],max_lift=max(z0),max_add=max(zz.max(0)),max_x=max(xx),max_d=max(bound),main_dot=score,ctrl_dot=8*96*7*(1<<(6+max(addr>>13).item())),online_dot=16*96*32768,history_sum=count*384,maximum_batch=count)
def run(write=True):
 r=[check(m)for m in tab18('cards')]
 if write:save18('ranges',r)
 else:assert [{a:str(b)for a,b in x.items()}for x in r]==tab18('ranges')
 print(*r[:2])
if __name__=='__main__':run()
