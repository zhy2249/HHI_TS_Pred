from twentysix import *
import numpy as np
from pack24 import deposit
def matrix(tag,n):
 info=tab26('palette'if tag=='pal'else 'dictionary')[n]
 assert int(info['id'])==n and info['mode' if tag!='pal'else 'offset']==('1'if tag!='pal'else '0')
 t=int(info['rows'])
 m=np.fromfile(work26/(('palette'if tag=='pal'else 'dict')+'.i16'),'<i2').reshape(-1,1+1536*17)[n].astype(int)
 ix=m[1:1537];x=m[1537:].reshape(1536,16)
 assert m[0]==32 and not (x%32).any() and len(np.unique(ix))==t
 v=np.zeros((t,16),int);v[ix]=x//32
 assert np.array_equal(v[ix]*32,x)
 return ix,v,info
def windows(idx):
 n=idx.max()+1;assert 256<=n<=384
 u=idx.reshape(4,384);left=set(u[[0,2]].ravel());right=set(u[[1,3]].ravel())
 assert max(len(left),len(right))<=256 and len(left|right)==n
 v=sorted(left-right)+sorted(left&right)+sorted(right-left)
 order=np.array(v);perm=np.argsort(order)
 bias=np.repeat([0,n-256,0,n-256],384)
 key=perm[idx]-bias
 assert key.min()>=0 and key.max()<=255 and np.array_equal(order[key+bias],idx)
 return order,key.astype('u1'),len(left),len(right),len(left&right)
def span(x):
 lo=127;hi=-128
 for g in range(3):
  rows=x.reshape(24,64,16)[np.r_[:6,6+6*g:12+6*g]]
  lo=min(lo,rows.min(1).sum(0).min());hi=max(hi,rows.max(1).sum(0).max())
 assert lo>=-128 and hi<=127
 return lo,hi
def body(tag,no):
 ix,v,q=matrix(tag,no);order,key,l,r,o=windows(ix);d=v[order];lo,hi=span(v[ix])
 if tag=='pal':
  L=np.array(list(map(int,q['alphabet'].split())))
  z=np.searchsorted(L,d);assert np.array_equal(L[z],d)
  buf=key.tobytes()+L.astype('i1').tobytes()+(z[:,::2]*1+16*z[:,1::2]).astype('u1').tobytes()
 else:buf=key.tobytes()+d.astype('i1').tobytes()
 return buf,dict(rows=len(v),direct=int(tag!='pal'),left=l,right=r,common=o,minimum=lo,maximum=hi,input=len(buf))
plan=[('Byte26','readout',16),('Wide26','pal',11),('Mid26','pal',16),('Slim26','pal',21)]
def pack(save=True):
 b=work24/'Joint24.bin';a=b.with_suffix('.bin.pulse');assert sha(b)==tab24('cards')[-1]['digest']
 z=b.read_bytes()[6400:];assert len(z)==21840
 cards=[];packed=[]
 for i,(label,t,j)in enumerate(plan):
  buf,info=body(t,j)
  f=work26/(label+'.bin');h=f.with_suffix('.bin.pulse')
  if save:deposit(f,buf+z);deposit(h,a.read_bytes())
  assert f.read_bytes()==buf+z and h.read_bytes()==a.read_bytes()
  cards.append(dict(name=label,code=hex(0xd6d1+i),ref=t,slot=j,**info,model=f.name,digest=sha(f),feedback=sha(h),bank=len(buf)+len(z),fixed=46468-6400+len(buf)))
  rows=[r for r in tab26(t) if int(r['model'])==j]
  assert len(rows)==25
  for q in rows:packed.append(dict(i=q['i'],label=label,digest=q['digest'],payload=q['payload'],cost=q['cost']))
 if save:save26('cards',cards);save26('packed',packed)
 else:
  for k,y in [('cards',cards),('packed',packed)]:assert tab26(k)==[{a:str(b)for a,b in v.items()}for v in y]
 return cards
if __name__=='__main__':pack()
