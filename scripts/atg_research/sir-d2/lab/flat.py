from base import *
from share import loadc
import numpy as np
def flatten(tag,target):
 # Variable depth shared response, {-2^(b-1),...,2^(b-1)-1} x dyadic scale
 nm='r'+tag+'_'+str(target)
 terms=loadc('t'+tag)
 lines=['0 0\n'];rows=[]
 flags=[int(x.split()[2])for x in (meta/(tag+'.lin')).read_text().splitlines()]
 for l,(g,j,m,c,w,h) in enumerate(terms):
  d=m.bit_count();n=2**d
  if flags[l]:
   s=0;y=-1;v=np.rint(w[1<<np.arange(d)]-w[0]).astype(int);vv=np.array([sum(k for i,k in enumerate(v) if a>>i&1) for a in range(n)])
   b=round((w-vv)@h/h.sum());cols=v.tolist()
  elif not d:
   b=round(w[0]);s=1;y=0;cols=[];vv=np.array([0])
  else:
   bits=np.repeat(np.arange(2,6),12);step=np.tile(np.repeat(1<<np.arange(6),2),4)
   base=np.tile(np.array([round(c),round((w.max()+w.min())/2)]),24).astype(int)
   lo=-(1<<(bits-1));hi=-lo-1
   def act():
    return np.clip(np.rint((w[None,:]-base[:,None])/step[:,None]).astype(int),lo[:,None],hi[:,None])
   for _ in range(4):
    ids=act();base=np.rint(c-step*(ids@h)/h.sum()).astype(int)
   ids=act()
   err=((step[:,None]*ids+base[:,None]-w)**2)@h
   ref=(w-c)**2@h + h.sum()
   # reference one step of additional precision, one shared budget parameter
   penalty=ref*(target*.001)*(n/64)
   k=int(np.argmin(err+bits*penalty))
   b=int(base[k]);s=int(step[k]);y=-int(bits[k]);vv=ids[k]*s;cols=ids[k].tolist()
  lines.append(' '.join(map(str,[g,j,m,b,s,y,*cols]))+'\n')
  rows.append(' '.join(map(str,[g,j,m,0,*(b+vv)]))+'\n')
 write(models/(nm+'.atlas'),''.join(lines));write(models/(nm+'.indexed'),''.join(rows))
if __name__=='__main__':
 for tag in sys.argv[1:]:
  for v in ([0] if tag[0]=='F' else [18,60]):
   flatten(tag,v)

