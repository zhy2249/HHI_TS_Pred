from build33 import *
from node33 import cached
from pack24 import deposit
from make13 import stamp
import numpy as np
def arrange(save=True):
 index=[];proof=[]
 for q in tab30('cards'):
  tag=q['name'];b=int(q['bits']);n=int(q['banks'])
  original=work30/q['file'];assert sha(original)==q['digest']
  v=original.read_bytes();length=int(q['vector'])
  old=np.frombuffer(v[-length:],'u1').reshape(-1,b);fill=(136 if b==4 else 0)
  assert (old[240:256]==fill).all()
  used=np.flatnonzero((old[384:448]!=fill).any(1))
  assert len(used)==22
  legal=np.zeros(64,'u1');legal[used]=np.arange(1,23)
  now=np.vstack([old[:240],np.full((1,b),fill,'u1'),old[384+used],old[448:512],old[256:384],old[512:]])
  assert now.shape==(455+(n-4)*64,b)
  for j in range(n):
   p=128*j if j<4 else 512+(j-4)*64
   idx=lambda x:x if j==0 else 128+min(112,x)if j==1 else 327+x if j==2 else (240+int(legal[x])if x<64 else 199+x)if j==3 else 455+(j-4)*64+x
   a=[idx(k)for k in range(128 if j<4 else 64)]
   assert np.array_equal(now[a],old[p:p+len(a)])
   proof.append(dict(label=tag,bank=j,addresses=len(a),unique=len(set(a)),lo=min(a),hi=max(a),zero=sum((now[a]==fill).all(1)),digest=hashlib.sha256(now[a].tobytes()).hexdigest()))
  new=v[:-length]+legal.tobytes()+now.tobytes()
  f=work33/(tag+'.bin')
  if save:deposit(f,new)
  assert f.read_bytes()==new
  index.append(dict(label=tag,identity=q['code'],old=sha(original),digest=sha(f),width=b,banks=n,old_words=len(old),new_words=len(now),old_vector=length,new_vector=now.nbytes,remap=64,original=int(q['fixed']),fixed=int(q['fixed'])-length+now.nbytes+64,reduced=length-now.nbytes-64,old_params=len(v),new_params=len(new),feedback=int(q['state'])))
 for k,rows in [('compression',index),('address',proof)]:
  if save:save33(k,rows)
  else:assert tab33(k)==[{x:str(y)for x,y in a.items()}for a in rows]
 return index
def source(save=True):
 for kind in ('node','fold'):
  new='packed'+kind
  h=(lab33/(kind+'33.hpp')).read_text().replace('namespace '+('node33'if kind=='node'else'fused33'),'namespace '+new+'33').replace('"sum30.hpp"','"compact33.hpp"').replace('delta30::Sum30<N,Bits>','local33::Sum<N,Bits>')
  if kind=='node':
   h=h.replace('m.book.term[k.id(j)]','m.book.term[m.book.index(j,k.v[j])]').replace('rows[k.id(j)]','rows[m.book.index(j,k.v[j])]').replace('512+Key::code','455+Key::code').replace('640+quality','583+quality').replace('576+std::min','519+std::min').replace('704+(raw>>3)','647+(raw>>3)')
  assert 'k.id(' not in h
  f=lab33/(new+'33.hpp')
  if save:put(f,h)
  else:assert f.read_text()==h
def convert(host,label,sourcecode,pilotname):
 from_path=pathof(label,sourcecode)
 folder=pathof(label,pilotname);folder.mkdir(exist_ok=True)
 node=(sourcecode=='Node')
 c=(from_path/'RouteBin.cpp').read_text()
 c=c.replace('node33.hpp','packednode33.hpp').replace('node33::','packednode33::').replace('fold33.hpp','packedfold33.hpp').replace('fused33::','packedfold33::')
 c=c.replace('path30/work/'+label+'.bin','path33/work/'+label+'.bin').replace(stamp(work30/(label+'.bin')),stamp(work33/(label+'.bin')))
 assert c.count(stamp(work33/(label+'.bin')))==1
 put(folder/'RouteBin.cpp',c);put(folder/'Ratio28.h',(from_path/'Ratio28.h').read_text())
 objects=[work21/'Split21/Ctx.o',work30/label/'RouteVLC.o']
 for stem in (['RouteBin','Syntax']if node else ['RouteBin']):
  if stem=='Syntax':put(folder/'Syntax.cpp',(from_path/'Syntax.cpp').read_text())
  obj=folder/(stem+'.o')
  subprocess.run(opts(host,'DecoderLib')+['-c',folder/(stem+'.cpp'),'-o',obj],check=True);objects.append(obj)
 link(host,objects,app(label,pilotname));print(label,pilotname,sha(app(label,pilotname)),flush=True)
if __name__=='__main__':
 print(arrange());source()
 for n in sys.argv[2:]:
  for v,r in (('Node','Small'),('Pair','Direct')):convert(sys.argv[1],n,v,r)

