"""Bit layout for the numerical model. No video parser or arithmetic coder."""
from base import *
from rates import *
def rows(path):return [list(map(int,s.split()))for s in path.read_text().splitlines()]
def qual(a):
 m=re.fullmatch(r'(.+)<=(-?\d+)\)',a)
 return (m[1],int(m[2]))if m else(a,-1)
terms=get('atoms');form={(int(v['group']),int(v['slot']),int(v['bit'])):qual(v['term'])for v in terms}
fields=sorted({q[0]for q in form.values()})
assert len(fields)==406 and len(set(form.values()))==1436
teacher={(g,j):(b,a[:4],a[4:])for g,j,b,*a in rows(meta/'teacher.txt')}
intype={(int(x['group']),int(x['local'])):4 if int(x['original'])<292 else 8 for x in get('dictionary')}
tags=by(get('tags'),lambda x:int(x['group']))
routes={g:[(int(x['task']),int(x['mask']))for x in tags[g]] for g in range(20)}
assert set((g,s,mask)for g in routes for s,mask in routes[g])==set((int(x['group']),int(x['task']),int(x['pattern']))for x in get('counts'))
validrow=rows(meta/'ratio.dat')
assert len(validrow)==97
def spec(plan):
 gold={(g,j):(mask,v)for g,j,mask,_,*v in rows(models/(plan+'.indexed'))}
 if plan=='tI_F8':
  r=K=0;book=[];a=[]
  for (g,j),(m,w)in gold.items():
   assert m==63 and teacher[g,j][-1]==w
   step=functools.reduce(math.gcd,[q-min(w)for q in w])or 1
   bits=intype[g,j]
   a.append([g,j,m,min(w),step,-bits,*[(q-min(w))//step for q in w]])
 else:
  (r,K),*z=rows(models/(plan+'.atlas'));book=z[:K];a=z[K:]
 assert len(gold)==len(a)==354
 return gold,r,K,book,a
class Bits:
 def __init__(self,d=b''):
  self.d=bytearray(d);self.i=0;self.bits=co.Counter()
 def put(self,tag,n,v,signed=False):
  if signed:assert -(1<<(n-1))<=v<(1<<(n-1));v%=1<<n
  assert 0<=v<1<<n,(tag,v,n)
  self.bits[tag]+=n
  for k in range(n):
   if not self.i%8:self.d.append(0)
   self.d[-1]|=((v>>k)&1)<<(self.i%8);self.i+=1
 def get(self,n,signed=False):
  v=0
  for k in range(n):
   v|=((self.d[self.i//8]>>(self.i%8))&1)<<k;self.i+=1
  return v-(1<<n) if signed and v>>(n-1) else v
 def align(self):
  self.put('pad',(-self.i)%8,0)
def compile0(name):
 # The variable dictionary and trigger layout are generated only from fitting and development inputs.
 gold,r,K,book,a=spec(name);d=Bits();put=d.put
 put('header',8,r);put('header',8,lg(K)if K else 0)
 for row in validrow:
  for q in row:put('odds',16,q)
 for row in book:
  for q in row:put('book',5,q,True)
 starts=d.i//8
 for g in range(20):put('header',16,0)
 info=[];reused=co.defaultdict(set);refs=co.Counter()
 for g,channels in sorted(by(a,lambda x:x[0]).items()):
  pos=d.i//8;assert d.i%8==0
  d.d[starts+2*g:starts+2*g+2]=pos.to_bytes(2,'little')
  L=len(routes[g]);bias=[0]*L;out=[];qset=set()
  for _,j,m,off,mul,sign,*x in channels:
   bits=[k for k in range(6) if m>>k&1];deg=len(bits)
   off0,amp,orig=teacher[g,j];mx=[]
   for i,(task,mask)in enumerate(routes[g]):
    yes=mask>>j&1;mx.append(amp[task]*yes)
    bias[i]+=yes*(off0+amp[task]*off)
   mode='fixed';raw=[];type0=0;flip=0
   if not m:assert not x
   elif sign==-9:
    type0=9;raw=x;mode='character'
   elif sign==-1:
    type0=1;raw=x;mode='linear'
    bits=[v for v,t in zip(bits,x)if t];raw=[v for v in raw if v]
    if not bits:mode='fixed';type0=0
   elif sign<0:
    type0=-sign;mode='direct';raw=x
   else:
    type0=0;mode='shared';bits=[bits[k]for k in x[:deg]];flip=sign;raw=x[deg:]
    for k in raw:reused[k].add(families[g]);refs[k]+=1
   q=[form[g,j,k]for k in bits];qset.update(q)
   rec=dict(plan=name,group=g,slot=j,task=families[g],kind=mode,depth=len(q),codes=(0 if mode in ['fixed','linear']else len(raw)),terms=(len(q)if mode=='linear'else len(raw)//2 if mode=='character'else 0),payload_bits=(4+(len(q)+8)*(len(raw)//2)if mode=='character' else len(raw)*(8 if type0==1 else type0 or lg(K))),shift=lg(mul)if mul else 0)
   info.append(rec)
   out.append((j,mx,bits,mode,raw,type0,flip,mul))
  uni=sorted(qset)
  put('header',8,len(uni));put('header',5,sum(bool(x[2])for x in out));put('header',4,L)
  for b,h in uni:put('predicate',9,fields.index(b));put('predicate',15,h,True)
  for (task,mask),b in zip(routes[g],bias):
   put('routes',2,task);put('routes',30,mask);put('bias',16,b,True)
  for j,cof,bits,mode,raw,typ,flip,mul in out:
   k=len(bits)
   if not k:continue
   put('header',3,k);put('header',4,typ)
   if mode not in ['linear','character']:assert mul==1<<lg(mul);put('header',3,lg(mul))
   if mode=='shared':put('header',r,flip)
   for w in cof:put('routes',3,w,True)
   for i in bits:put('links',8,uni.index(form[g,j,i]))
   if mode=='character':
    put('slopes',4,len(raw)//2)
    for k0,c in zip(raw[::2],raw[1::2]):put('slopes',k,k0);put('slopes',8,c,True)
    continue
   for val in raw:
    if mode=='direct':put('direct',typ,val,name!='tI_F8')
    elif mode=='linear':put('slopes',8,val,True)
    else:put('refs',lg(K),val)
  d.align()
 assert d.i==sum(d.bits.values())==len(d.d)*8
 packed=root/'packed';packed.mkdir(exist_ok=True)
 f=packed/(name+'.model');f.write_bytes(bytes(d.d))
 b=d.bits;size=len(d.d)
 payload=sum(b[x]for x in ['slopes','book','refs','direct'])/8
 rs=dict(plan=name,query=sum(x['kind']in ['shared','direct']for x in info),linear=sum(x['kind']in['linear','character']for x in info),fixed=sum(x['kind']=='fixed'for x in info),slopes=sum(x['terms']for x in info),conditions=sum(x['depth']for x in info),local_tests=b['predicate']//24,book_size=K,book_used=len(reused),book_multi=sum(len(z)>1 for z in reused.values()),book_nine=sum(len(z)==9 for z in reused.values()),multi_ref=sum(refs[k]for k,z in reused.items()if len(z)>1),selectors=sum(refs.values()),responses=payload,packed=size,sha256=sha(f))
 for s0 in ['book','slopes','refs','direct','links','predicate','header','routes','bias','odds','pad']:rs[s0+'_bits']=b[s0]
 return rs,info
def unpack(plan):
 buf=Bits((root/'packed'/(plan+'.model')).read_bytes());read=buf.get
 r=read(8);k=read(8);K=1<<k if k else 0
 assert [[read(16),read(16)]for _ in range(97)]==validrow
 book=[[read(5,True)for _ in range(1<<r)]for _ in range(K)]
 starts=[read(16)for _ in range(20)]
 rep={}
 for g,p in enumerate(starts):
  if not p:assert g==12;continue
  assert buf.i==p*8
  length,n,ln=read(8),read(5),read(4)
  qs=[(fields[read(9)],read(15,True))for _ in range(length)]
  rd=[(read(2),read(30),read(16,True))for _ in range(ln)]
  terms0=[]
  for j in range(n):
   dep,kind=read(3),read(4);sc=1 if kind in [1,9] else 1<<read(3);flip=read(r)if not kind else 0
   coefs=[read(3,True)for _ in range(ln)]
   pred=[qs[read(8)]for _ in range(dep)]
   out=[];ids=[]
   if kind==9:
    ids=[(read(dep),read(8,True))for _ in range(read(4))]
    out=[sum(q for mk,q in ids if (j&mk).bit_count()%2)for j in range(1<<dep)]
   elif kind==1:
    ids=[read(8,True)for _ in range(dep)]
    out=[sum(c for i,c in enumerate(ids) if j>>i&1)for j in range(1<<dep)]
   elif kind==0:
    ids=[read(k)for _ in range(1<<max(0,dep-r))]
    out=[sc*book[ids[(j^flip)>>r]][(j^flip)% (1<<r)]for j in range(1<<dep)]
   else:
    ids=[read(kind,plan!='tI_F8')for _ in range(1<<dep)]
    out=[sc*v for v in ids]
   terms0.append((kind,coefs,pred,out,ids))
  assert not read((-buf.i)%8)
  rep[g]=(rd,terms0)
 assert buf.i==8*len(buf.d);return rep
def verify(plan):
 # Every possible old six-bit address for every slot, and every supported gate. Test by additive differences from the row origin.
 rep=unpack(plan)
 gold,r,K,book,a=spec(plan);loaded={}
 rows0=[]
 for g,z in sorted(by(a,lambda x:x[0]).items()):
  rd,terms0=rep[g]
  assert [(s,m)for s,m,b in rd]==routes[g]
  base0=[0]*len(rd);i=0
  for _,j,m,off,mul,sign,*x in z:
   p0=[v for v in range(6)if m>>v&1];d=len(p0)
   keep=p0
   if sign==-1:keep=[v for yy,v in zip(x,p0) if yy]
   elif sign>=0:keep=[p0[u]for u in x[:d]]
   mk,vals=gold[g,j];assert mk==m and len(vals)==1<<d
   if keep:
    kind,cf,pr0,out,codes=terms0[i];i+=1;assert pr0==[form[g,j,v]for v in keep]
    assert cf==[teacher[g,j][1][s]*(ma>>j&1)for s,ma,b in rd]
   for aa in range(64):
    val=vals[sum(((aa>>v)&1)<<ii for ii,v in enumerate(p0))]
    y0=out[sum(((aa>>v)&1)<<ii for ii,v in enumerate(keep))]if keep else 0
    assert val==off+y0,(plan,g,j,aa,val,off+y0)
   for l,(s,mk,b)in enumerate(rd):
    if mk>>j&1:base0[l]+=teacher[g,j][0]+teacher[g,j][1][s]*off
  assert i==len(terms0)and base0==[b for _,_,b in rd]
  for l,(s,mask,b)in enumerate(rd):
   live=[z for z in terms0 if z[1][l]]
   num=sum(len(t[2])for t in live)
   tests=set(q for t in live for q in t[2]);ff=co.Counter(h for h,q in tests)
   counts=sum(t[0]not in [1,9] for t in live);read2=sum(t[0]==0 for t in live)
   lin=sum(len(t[4]) for t in live if t[0]in [1,9])
   parity=sum(m.bit_count()-1 for t in live if t[0]==9 for m,val in t[4])
   pterm=co.Counter()
   for r0 in live:
    if r0[0]in [1,9]:
     for mm,coef in (r0[4]if r0[0]==9 else [(1<<i,b)for i,b in enumerate(r0[4])]):
      sf=set()
      for i0,sign0 in enumerate(r0[2]):
       if mm>>i0&1:sf.symmetric_difference_update({sign0})
      if sf:pterm[tuple(sorted(sf))]+=coef*r0[1][l]
   reduced=sum(1 for k,v in pterm.items()if v)
   xuse=sum(len(k)-1 for k,v in pterm.items()if v)
   lo=b+sum(min(a[3])*a[1][l]if a[1][l]>0 else max(a[3])*a[1][l]for a in live)
   hi=b+sum(max(a[3])*a[1][l]if a[1][l]>0 else min(a[3])*a[1][l]for a in live)
   bound=abs(b)+sum(max(abs(min(a[3])),abs(max(a[3])))*abs(a[1][l])for a in live)
   assert bound<32768
   rows0.append(dict(plan=plan,group=g,id=families[g],role=s,pattern=mask,raw=num,checks=len(tests),fields=len(ff),rank=sum(lg(t+1)for t in ff.values()),chain=max([lg(t+1)for t in ff.values()]+[0]),lookup=counts,indirect=read2,reads=counts+read2,slopes=lin,acc=counts+lin,xor=parity,fused_acc=counts+reduced,fused_xor=xuse,lo=lo,hi=hi,bound=bound))
 return rows0
def run():
 plans=['tI_F8']+[n for n in two if n[0] in 'urck']
 prices=[];rows1=[];aux=[]
 for m in plans:
  v,d=compile0(m);aux.extend(d)
  p0=verify(m);assert len(p0)==48
  ll={k:max(q[k]for q in p0)for k in ['checks','lookup','reads','slopes','acc','bound','chain','xor']}
  v.update({'max_'+k:x for k,x in ll.items()});rows1.extend(p0);prices.append(v)
  print(m,v['query'],v['linear'],v['fixed'],v['responses'],v['packed'],v['book_multi'])
 for r in prices:
  r['payload_drop']=100*(1-r['responses']/prices[0]['responses']);r['packed_drop']=100*(1-r['packed']/prices[0]['packed'])
 assert prices[0]['responses']==13312
 save('footprint',prices);save('gate_ops',rows1);save('components',aux)
if __name__=='__main__':run()
