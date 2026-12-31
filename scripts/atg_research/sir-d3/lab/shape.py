from encode_model import *
from pathlib import Path
import re
def numid(gg,id0):return int(id0)
def qual(a):
 m=re.fullmatch(r'(.+)<=(-?\d+)\)',a)
 return (m[1],int(m[2]))if m else(a,-1)
keys=sorted({qual(z)[0] for z in words.values()})
ff={qual(v):t0 for t0,v in enumerate(sorted(set(words.values())),start=1)}
assert len(keys)<=512 and len(ff)==1436
def checks(g,j):return [qual(term(g,6*j+k))for k in range(6)]
def flat_prog(entries,g):
 rt=roster(g)
 biases=[0 for _ in rt];stages=[];inputs0=set()
 for row in entries:
  assert g==row['g']
  k=row['k'];j=row['j'];v=SP[k];h=v['support'];bits=[q for q in range(6) if h>>q&1]
  bias,a,w0=T[g,j]
  cof=[]
  for idx,task,mask in rt:
   used=mask>>j&1;m=a[task]*used;cof.append(m);biases[idx]+=used*bias+m*row['b']
  if k:
   out=[checks(g,j)[b]for b in bits]
   def pext(m):return sum((m>>k&1)<<i for i,k in enumerate(bits))
   kind=v['kind']
   extra=[];order=0;pol=0
   if kind==1:
    extra=[pext(k)for k in v['words']]
   if kind==2:
    order=pext(v['count']);pol=pext(v['flip'])
   if v['levels']==2 and kind==0:
    assert row['bits']==8 and row['v'][0]==0 and row['shift']==0
    stages.append([3,cof,out,0,[],0,0,8,[row['v'][1]]])
   else:
    stages.append([kind,cof,out,row['shift'],extra,order,pol,row['bits'],row['v']])
   inputs0.update(out)
  if row.get('slope'):
   out=[checks(g,j)[row['feature']]];inputs0.update(out)
   stages.append([3,cof,out,0,[],0,0,8,[row['slope']]])
 return [g,rt,biases,sorted(inputs0),stages]
class Buffer:
 def __init__(self,a=None):
  self.data=bytearray(a or b'');self.k=0;self.used=co.Counter()
 def put(self,col,n,a,sgn=False):
  if sgn:assert -(1<<(n-1))<=a<1<<(n-1),(n,a);a%=1<<n
  assert 0<=a<1<<n,(col,n,a)
  self.used[col]+=n
  for i in range(n):
   if self.k%8==0:self.data.append(0)
   self.data[-1]|=(a>>i&1)<<(self.k%8);self.k+=1
 def get(self,n,sgn=False):
  x=0
  for i in range(n):
   x|=(self.data[self.k>>3]>>(self.k%8)&1)<<i;self.k+=1
  if sgn and x>>(n-1):x-=1<<n
  return x
magnitudes=[0,-1,1,-2,2,-4,4,-8,8,-16,16]
def pack(prog,adj,dyad=False):
 g,rt,bias,Q,rows=prog
 d=Buffer();b=d.put
 b('directory',16,0);b('directory',8,g);b('directory',1,int(bool(adj)));b('directory',1,int(dyad));b('directory',8,len(Q));b('directory',6,len(rows));b('directory',4,len(rt))
 for field,val in Q:b('labels',9,keys.index(field));b('labels',15,val,True)
 for i,t0,mask in rt:
  b('gates',2,t0);b('gates',30,mask);b('offset',16,bias[i],True)
  if adj:
   g0,j0,r,s,w,h,param=adj[i];assert g0==g and i==j0
   b('correction',1,int(h>=0))
   if h>=0:
    b('correction',3,r);b('correction',2,s);b('correction',3,w);b('correction',2,min(h,2))
    if h>=2:b('correction',8,h-2)
    for i0,p0 in enumerate(param):
     if dyad and h>=1 and i0%2:b('correction',4,magnitudes.index(p0))
     else:b('correction',6,p0,True)
 for kind,cf,y,shift,ex,order,sign,bits,code in rows:
  m=len(y)
  b('header',2,kind);b('header',3,m);b('header',3,shift);b('header',3,bits-1)
  for c in cf:b('gates',3,c,True)
  for v in y:b('links',8,Q.index(v))
  if kind==1:
   b('transform',3,len(ex))
   for k in ex:b('transform',m,k)
  if kind==2:
   b('transform',m,order);b('transform',m,sign)
  for q in code:b('slopes' if kind==3 else 'response',bits,q,True)
 b('pad',(-d.k)%8,0)
 assert sum(d.used.values())==len(d.data)*8
 d.data[0:2]=len(d.data).to_bytes(2,"little")
 return d
def recover(g,raw,cal,dyad=False):
 d=Buffer(raw);b=d.get
 assert b(16)==len(raw) and b(8)==g and b(1)==int(bool(cal)) and b(1)==int(dyad)
 n,l,o=b(8),b(6),b(4)
 tests=[(keys[b(9)],b(15,True))for _ in range(n)]
 rt=[];bias=[];adj=[]
 for j in range(o):
  rt.append((j,b(2),b(30)));bias.append(b(16,True))
  if cal:
   if not b(1):adj.append([g,j,0,0,0,-1,[]]);continue
   r,s,t0,kind=b(3),b(2),b(3),b(2)
   if kind==2:kind+=b(8)
   a=[magnitudes[b(4)] if dyad and kind and k0%2 else b(6,True)for k0 in range(2<<r if kind else (1<<(r+s)))]
   adj.append([g,j,r,s,t0,kind,a])
 result=[]
 for _ in range(l):
  kind,m,shift,bits=b(2),b(3),b(3),b(3)+1
  cf=[b(3,True)for _ in rt];inp=[tests[b(8)]for _ in range(m)]
  extra=[];order=sign=0;N=1<<m
  if kind==1:extra=[b(m)for _ in range(b(3))];N=1<<len(extra)
  if kind==2:order,sign=b(m),b(m);N=(order.bit_count()+1)<<(m-order.bit_count())
  if kind==3:N=1
  vals=[b(bits,True)for _ in range(N)]
  result.append([kind,cf,inp,shift,extra,order,sign,bits,vals])
 assert d.k+7>=len(raw)*8 and not b((-d.k)%8)
 return [g,rt,bias,tests,result],adj
def slotvalue(y,x):
 kind,cf,inp,shift,extra,order,sign,bs,v=y
 if kind==0:key=x
 elif kind==1:key=sum(((x&mask).bit_count()%2)<<i for i,mask in enumerate(extra))
 elif kind==2:
  rem=[i for i in range(len(inp))if not (order>>i&1)]
  key=(((x^sign)&order).bit_count()<<len(rem))+sum((x>>k&1)<<i for i,k in enumerate(rem))
 else:return x*v[0]
 return v[key]<<shift
def test(entries,g,corr,dyad=False):
 prog=flat_prog(entries,g);b=pack(prog,corr,dyad)
 R,P=recover(g,b.data,bool(corr),dyad);assert R==prog and P==corr
 _,rt,offset,_,jobs=R
 count=0
 for q in entries:
  nb=int(q['k']!=0)+int(bool(q.get('slope')))
  sub=jobs[count:count+nb];count+=nb
  stage=checks(g,q['j']);e=[]
  for a in range(64):
   val=q['b']
   for y in sub:
    form=y[2];idx0=[stage.index(v) for v in form]
    assert len(set(stage))==6 or g not in core
    key=sum((a>>j&1)<<k for k,j in enumerate(idx0))
    val+=slotvalue(y,key)
   e.append(val)
  assert np.array_equal(direct(q),e)
 assert count==len(jobs)
 return prog,b
def countops(prog):
 g,rt,bias,tests,rows=prog
 ans=[]
 for u,task,mask in rt:
  use=[r for r in rows if r[1][u]]
  qs=set(q for r in use for q in r[2]);n=sum(len(x[2])for x in use)
  xo=sum(sum(q.bit_count()-1 for q in r[4])+(r[6]!=0)for r in use)
  pc=sum(r[0]==2 for r in use);sh=sum(r[3]>0 for r in use)
  bound=abs(bias[u])+sum(max(abs(v)for v in r[-1])*(1<<r[3])*abs(r[1][u])for r in use)
  assert bound<32768
  lin=sum(len(r[-1])<=2 for r in use)
  tiny=sum(len(r[-1])>2 and r[7]*len(r[-1])<=64 for r in use)
  active=[r for r in use if len(r[-1])>2]
  ans.append(dict(group=g,mode=u,role=task,pattern=mask,original=mask.bit_count(),variables=len(set(q[0] for q in qs)),tests=len(qs),wired=n,reads=len(active),small=tiny,linear=lin,add=len(use),xor=xo,pop=pc,shift=sh,limit=bound))
 return ans
def resources(tag,trim=True):
 dyad=tag.split('-')[-1] in ['bit','safe','partial']
 name=tag.split('-')[0];raw0=pointer(models/(name+'.json'))
 adjs=pointer(models/(tag+'.adj'))if '-'in tag else []
 result=[];gates=[];blocks=[]
 for g,rr in by(raw0,lambda q:q['g']).items():
  A=[q for q in adjs if q[0]==g]
  if trim:
   prog=flat_prog(rr,g);d=pack(prog,A,dyad)
  else:prog,d=test(rr,g,A,dyad)
  for entry in countops(prog):
   i=entry['mode'];kind=-1 if not A else A[i][5]
   if kind>1:
    x=kind-2;assert entry['pattern']>>(x//6)&1
    assert qual(term(g,x)) in set(q for row0 in prog[-1] if row0[1][i] for q in row0[2])
   entry.update(calc=int(kind>=0),multiply=int(kind>=1 and not dyad),variable_shift=int(kind>=1 and dyad),serial=int(kind==0),act=int(kind>1))
   gates.append(entry)
  v=d.used;blocks.append(bytes(d.data))
  m=[q[0]for q in prog[4]]
  row=dict(model=tag,group=g,raw=len(rr),branches=sum(len(r[-1])>2 for r in prog[4]),linear=sum(len(r[-1])<=2 for r in prog[4]),plain=sum(r[0]==0 and len(r[-1])>2 for r in prog[4]),parity=sum(r[0]==1 and len(r[-1])>2 for r in prog[4]),pop=m.count(2),questions=len(prog[3]),size=len(d.data),payload=(v['response']+v['slopes']+v['correction'])/8)
  for key in 'labels links header directory gates offset transform slopes response correction pad'.split():row[key+'_bits']=v[key]
  result.append(row)
 return result,gates,blocks
def testitems():
 for n in ['tI_F8','P1_6','F1_6','F2_6','J2_6','J3_6','V4_6','C4_18','C5_18','U5_6','U4_6']:
  summary,gate,_=resources(n,False)
  print(n,*[sum(x[j]for x in summary)for j in ['size','payload','questions','branches','linear','plain','parity','pop']])
if __name__=='__main__':testitems()
