from twentyfive import *
import numpy as np
from pack24 import deposit
plan=[('Keep25',0,0,-1,-1),('Entry25',16,0,6,-1),('Side25',32,8,14,10),('Path25',56,8,21,18)]
def pack(write=True):
 parent=tab24('cards')[-1];base=work24/'Joint24.bin';prev=base.read_bytes();mem=base.with_suffix('.bin.pulse').read_bytes()
 assert sha(base)==parent['digest']and sha(base.with_suffix('.bin.pulse'))==parent['feedback']
 p=np.fromfile(work25/'pool.i16','<i2').reshape(-1,130)
 f=np.fromfile(work25/'motion.i16','<i2').reshape(-1,16,2)
 t0=2304+4096+2848+3072+7040
 assert len(prev)==28240 and len(mem)==47*48
 cards=[];rows=[]
 for n,(name,N,G,i,j) in enumerate(plan):
  if N:
   z=p[i,:128].reshape(2,64);assert not z[:,N:].any()and p[i,129]==6
   seq=z[:,:N].tobytes()+p[i,128:129].tobytes()
   if G:
    a=f[j][:G];assert not f[j,G:,1].any()and (a[:,0]%56<N).all()and (a>=0).all() and (a[:,1]<=127).all()
    seq+=(np.r_[a[:,0],a[:,1]]).astype('u1').tobytes()
   assert len(seq)==4*N+2+2*G
   u=t0+32*14;v=t0+1536+16*14
   data=prev[:u]+prev[u+96:v]+prev[v+48:]+mem[:48*14]+mem[48*17:]+seq
   refs=[r for r in tab25('loop')if r['model']==str(i)and r['mode']==str(j)]
  else:
   seq=b'';data=prev+mem;refs=[r for r in tab25('phase_address_select')if r['mode']=='1'and r['mask']=='0']
  assert len(refs)==25
  rows.extend(dict(i=r['i'],label=name,digest=r['digest'],payload=r['payload'],cost=r['cost'])for r in refs)
  file=work25/(name+'.bin')
  if write:deposit(file,data)
  assert file.read_bytes()==data
  cards.append(dict(name=name,code=hex(0xd6c1+n),width=N,g=G,law=i,loop=j,prog=len(seq),removed=288 if N else 0,model=file.name,digest=sha(file),bank=len(data),fixed=46468+len(data)-len(prev)-len(mem)))
 if write:save25('cards',cards);save25('packed',rows)
 else:
  for k,w in [('cards',cards),('packed',rows)]:assert tab25(k)==[{a:str(b)for a,b in r.items()}for r in w]
 return cards
if __name__=='__main__':pack()
