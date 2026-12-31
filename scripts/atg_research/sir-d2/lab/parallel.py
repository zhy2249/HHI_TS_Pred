from image import *
import random
def mux(p,l,r):
 # Huffman coding not required. Put aligned short parity terms in the same 64-bit packet, keeping long terms together.
 terms=co.Counter();ref={}
 for typ,g,cond,values,masks in r:
  if typ not in [1,9]or not g[l]:continue
  if typ==1:masks=[(1<<i,b)for i,b in enumerate(masks)]
  for mask,u in masks:
   support=set()
   for ii,q in enumerate(cond):
    if mask>>ii&1:support.symmetric_difference_update({q})
   if support:terms[tuple(sorted(support))]+=g[l]*u
 live=sorted(((k,v)for k,v in terms.items() if v),key=lambda z:(-len(z[0]),-abs(z[1]),z[0]))
 out=[];checks=xors=pcs=0;allwords=0
 for t0 in range(0,len(live),64):
  r0=live[t0:t0+64];n=len(r0);d=len(r0[0][0]);bits=max(abs(v).bit_length()for k,v in r0)
  masks=[sum(((abs(v)>>j)&1)<<i for i,(k,v)in enumerate(r0))for j in range(bits)]
  neg=sum(int(v<0)<<i for i,(k,v)in enumerate(r0))
  assert all(z<(1<<64)for z in masks+[neg])
  # Fanout to the bit lanes is wiring in this count. No dynamic LUT indices.
  xors+=d-1;pcs+=sum(x!=0 for x in masks);allwords+=sum(x!=0 for x in masks)+(neg!=0)
  out.append((r0,masks,neg))
  for j,(k,v)in enumerate(r0):
   rec=sum(((m>>j)&1)<<b for b,m in enumerate(masks))
   assert rec*(1-2*(neg>>j&1))==v
 def check(data):
  target=0
  for typ,z,cond,values,aux in r:
   if typ in [1,9]and z[l]:target+=values[sum(data[c]<<i for i,c in enumerate(cond))]*z[l]
  got=0
  for part,masks,neg in out:
   word=0
   for y in range(len(part[0][0])):
    word^=sum((data[k[y]] if len(k)>y else 0)<<i for i,(k,v)in enumerate(part))
   got+=sum(((word^neg)&s).bit_count()<<b for b,s in enumerate(masks))-sum(-v for k,v in part if v<0)
  assert target==got
 obs=sorted({a for typ,z,cond,*_ in r if typ in [1,9]and z[l]for a in cond})
 rand=random.Random(311*len(obs)+l)
 for n in range(12):check({q:(n if n in[0,1]else rand.getrandbits(1)) for q in obs})
 return dict(terms=len(live),packets=len(out),wire=sum(len(x)for x,w in live),xor64=xors,popcount=pcs,mask_words=allwords,raw_extra=8*allwords,neg=sum(any(v<0 for k,v in x) for x,_,_ in out),maxdegree=max([len(k)for k,v in live]+[0]))
def parts():
 seq=[];a=[];gates=[]
 evidence=idx(get('gate_ops'),'plan','group','role','pattern')
 marks=['terms','packets','wire','xor64','popcount','mask_words','neg']
 for plan in extra:
  rep=unpack(plan);cfg=co.defaultdict(co.Counter);num=co.Counter();ps={}
  for g,(rd,r) in rep.items():
   for l,(s,m,b)in enumerate(rd):
    t0=ps[g,s,m]=mux(g,l,r)
    ref=evidence[plan,str(g),str(s),str(m)]
    assert int(ref['fused_acc'])==int(ref['lookup'])+t0['terms']and int(ref['fused_xor'])==t0['wire']-t0['terms']
    gates.append(dict(plan=plan,group=g,role=s,mask=m,**t0))
  for r in get('counts'):
   if r['set']!='v':continue
   case=cases0[int(r['case_id'])]
   if av[case['case'],]['full']!='1':continue
   item=ps[int(r['group']),int(r['task']),int(r['pattern'])]
   for w in pools(case,'full'):
    for k in marks:cfg[w,case['cfg']][k]+=int(r['count'])*item[k]
  for r0 in get('usage'):
   if r0['plan']!=plan:continue
   tag=r0['sample'],r0['cfg']
   avg={k:cfg[tag][k]/int(r0['regular'])for k in marks}
   v=dict(plan=plan,sample=tag[0],cfg=tag[1],n=int(r0['regular']),lookups=float(r0['lookup']),**avg,weights64_all=sum(z['raw_extra']for z in ps.values()),maxpc=max(z['popcount']for z in ps.values()))
   if tag[0]=='main'and plan in ['cX14','cY11','cY22']:print(plan,*tag,*(round(v[k],2)for k in ('lookups','terms','packets','wire','xor64','popcount','weights64_all','maxpc')))
   a.append(v)
 save('packet',a);save('packet_gates',gates)
if __name__=='__main__':parts()
