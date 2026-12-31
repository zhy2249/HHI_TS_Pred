from compile16 import *
import collections
def qual(a):
 m=re.fullmatch(r'(.+)<=(-?\d+)\)',a)
 return (m[1],int(m[2]))if m else(a,-1)
def metadata():
 for name in ['tags','atoms','dictionary']:
  w=tb16/('ref_'+name+'.csv')
  if not w.exists():
   u=read(p/'sir-d2/tables'/(name+'.csv'))
   if name=='tags':u=[{k:v[k] for k in ('group','task','mask')}for v in u]
   if name=='dictionary':u=[{k:v[k]for k in ('group','local','original')}for v in u]
   save16('ref_'+name,u)
 form={(int(v['group']),int(v['slot']),int(v['bit'])):qual(v['term'])for v in tab16('ref_atoms')}
 fields=sorted({q[0]for q in form.values()});assert len(fields)==406
 intype={(int(v['group']),int(v['local'])):4 if int(v['original'])<292 else 8 for v in tab16('ref_dictionary')}
 gates=collections.defaultdict(list)
 for r in tab16('ref_tags'):gates[int(r['group'])].append((int(r['task']),int(r['mask'])))
 data=(d5/'meta/E10Probability.h').read_text().split('oddsRatio[97] = {',1)[1].split('};',1)[0]
 ratio=[int(a)for a in re.findall(r'\d+',data)];assert len(ratio)==194
 return form,fields,intype,gates,ratio
class Bits:
 def __init__(self):
  self.out=0;self.n=0;self.stats=collections.Counter();self.values=[]
 def put(self,key,w,x,s=False):
  x=int(x);w=int(w)
  if s:assert -(1<<(w-1))<=x<(1<<(w-1)),(key,w,x);x%=1<<w
  assert 0<=x<1<<w,(key,w,x)
  self.out|=x<<self.n;self.n+=w;self.stats[key]+=w;self.values.append((x,w))
 def align(self):self.put('pad',(-self.n)%8,0)
 def raw(self):
  x=self.out
  for z,n in self.values:assert (x&((1<<n)-1))==z;x>>=n
  assert not x
  return bytearray(self.out.to_bytes(self.n//8,'little'))
def pack(label,code):
 form,fields,intype,gates,ratio=metadata()
 base=label=='567'
 if not base:
  fix=[v for v in tab16('mixed_layout')if v['key']==code]
  assert len(fix)==354
  X=np.fromfile(sig(code),dtype='i1').astype(int).reshape(354,64)
 else:X=D[:,7:]
 b=Bits();put=b.put
 put('header',16,0)
 for r in ratio:put('odds',16,r)
 for _ in range(20):put('header',16,0)
 group=[];starts={};calls=0;tests=0
 for g,n in enumerate(width):
  if not n:continue
  starts[g]=b.n//8
  gate=gates[g];bias=[0]*len(gate);uni=set();rows=[];replay=[];link=0;lookup=0
  for j in range(n):
   i=index[g]+j;w=X[i]
   if base:mask=63;typ=intype[g,j];factor=math.gcd(*(int(v-min(w))for v in w))or 1
   else:mask=int(fix[i]['mask']);typ=int(fix[i]['bits']);factor=int(fix[i]['step'])
   bits=[q for q in range(6)if mask>>q&1]
   cells=[q for q in range(64)if not q&~mask]
   bias0=int(min(w));data=[int(w[q]-bias0)//factor for q in cells];mx=[]
   assert all(0<=q<1<<typ for q in data)
   for q in range(64):
    assert w[q]==bias0+factor*data[sum(((q>>u)&1)<<num for num,u in enumerate(bits))]
   for t,(r,h)in enumerate(gate):
    on=h>>j&1;mult=int(D[i,3+r])*on;mx.append(mult);bias[t]+=on*int(D[i,2])+mult*bias0
   if not bits:continue
   cond=[form[g,j,q] for q in bits];uni.update(cond)
   rows.append((bits,typ,mx,data,cond,factor));link+=len(bits);lookup+=len(bits)>1
   if not base:calls+=int(fix[i]['active'])*(len(bits)>1);tests+=int(fix[i]['active'])*len(bits)
  uni=sorted(uni)
  put('header',8,len(uni));put('header',5,len(rows));put('header',4,len(gate))
  for x,r in uni:put('predicates',9,fields.index(x));put('predicates',15,r,True)
  for (t,m),v in zip(gate,bias):put('routes',2,t);put('routes',30,m);put('bias',16,v,True)
  for bits,typ,mx,data,cond,factor in rows:
   assert factor==1<<int(math.log2(factor))
   put('header',3,len(bits));put('header',4,typ);put('header',3,int(math.log2(factor)))
   for v in mx:put('routes',3,v,True)
   for x in cond:put('links',8,uni.index(x))
   for v in data:put('responses',typ,v)
  b.align()
  group.append(dict(label=label,g=g,live=len(rows),tables=lookup,tests=link,predicates=len(uni),gates=len(gate),data=b.n//8-starts[g]))
 data=b.raw()
 for g,j in starts.items():data[390+2*g:392+2*g]=int(j).to_bytes(2,'little')
 assert len(data)*8==sum(b.stats.values())
 for g,p0 in starts.items():assert int.from_bytes(data[390+2*g:392+2*g],'little')==p0
 if base:assert len(data)==22235 and b.stats['responses']==13312*8
 f=work16/(label+'.model')
 if f.exists():assert f.read_bytes()==data
 else:f.write_bytes(data)
 return dict(label=label,code=code,total=len(data),tables=sum(v['tables']for v in group),terms=sum(v['tests']for v in group),distinct=sum(v['predicates']for v in group),**{key:x/8 for key,x in b.stats.items()},calls=calls if not base else 785477190,tests=tests if not base else 785477190*6,sha=sha(f)),group
def run(write=True):
 rows=[];groups=[]
 for tag,name in [('567','Original')]+[(k,v[0])for k,v in vers.items()]:
  z,g=pack(tag,name);rows.append(z);groups.extend(g);print(z)
 for k,z in [('storage',rows),('per_bank',groups)]:
  if write:save16(k,z)
  else:assert tab16(k)==[{a:str(b)for a,b in v.items()}for v in z]
if __name__=='__main__':run()
