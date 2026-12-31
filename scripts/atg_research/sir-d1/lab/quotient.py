from parse_tree import *
import numpy as np
F=fam();labels=np.r_[0,2:2726].astype('i4');U=len(labels)
assert U==2725
A=labels//2;B=labels%2;G=np.r_[0,np.array(F)+1][A]
def context(fn,k):
 if fn=='additive':return k,[c for c,z in enumerate(F)if z==k]
 if fn=='njThirty':return int(k>0),list(range([0,10,16,21][k],[10,16,21,25][k]))
 if fn=='nj3':
  if k<24:return 13,[c for c,z in enumerate(F)if z==13]
  return 10,[c for c,z in enumerate(F)if z==10 and (0 if c<750 or 1125<=c<1164 else 1 if c<789 or c>=1164 else 2)==k%4]
 assert fn=='qTwo'
 g=6 if k//4 in [2,16]else 14
 def term(c):
  if g==6:return 0 if c<72 else 1 if 98<=c<=101 else 2 if c<87 else 3
  return 0 if c<1221 else 1 if c<1223 else 2 if c==1223 else 3
 return g,[c for c,z in enumerate(F)if z==g and term(c)==k%4]
def tests(mode):
 assert 'if(g==12)return false' in header
 assert re.findall(r'\{.*?\}',header.split('familyRoute[limit+1][21]={',1)[1].split('};',1)[0])[mode].replace(' ','')=='{2,2,2,2,1,1,1,1,1,1,50,50,50,5,5,5,5,1,1,1,1}'
 which=re.findall(r'\{.*?\}',header.split('taskBank[limit-505][8]={',1)[1].split('};',1)[0])[mode-506]
 assert list(map(int,re.findall(r'\d+',which)))==([2]*4+[22]*4 if mode==508 else [16]*4+[35]*4)
 prov=header.split('providers[limit+1]={')[1].split('};')[0].split(',')
 assert int(prov[mode])==8
 direct={r'p.history&65535))':16,r'p.history>>16)&65535))':20,r'p.history&1))':400,r'p.history>>1)&2047)-int(c)+2048)':401}
 z=[]
 for fam_,fn,k,part in blocks(mode):
  g,cs=context(fn,k);assert cs and families[g]==fam_
  deps=set()
  for line in part.splitlines():
   symbols=set(re.findall(r'\b[qz]\d+\b',line));d=re.search(r'const uint16_t ([qz]\d+)\s*=\s*(.*);',line)
   if d:
    if 'history'in line or (symbols & deps):
     assert int(d[1][1:])in (*range(16,32),33,35,37,38,195,196)
     deps.add(d[1])
    continue
   if not ('history'in line or symbols&deps):continue
   assert '<='in line,line
   for term in line.split('|'):
    if 'history'in term:
     codes=[(n,r)for pat,n in direct.items()for r in re.findall(re.escape(pat)+r'<=(\d+)',term)]
     assert len(codes)==1,term
    else:
     grp=set(re.findall(r'\b[qz]\d+\b',term))&deps
     if not grp:continue
     codes=[(int(u[1:]),r)for u in grp for r in re.findall(r'\b'+u+r'\s*<=\s*(\d+)',term)]
     assert len(codes)==1,term
    v,h=codes[0]
    yield fam_,fn,k,g,cs,v,int(h)
def bits(v,h,g,cs):
 if 16<=v<=31:
  j,z=divmod(v-16,4)
  if z==0:yield j,labels<=h
  if z==1:yield j,A<=h
  if z==2:yield j,G<=h
  if z==3:
   for c in cs:yield j,np.where(labels==0,0,1+2*(A==c+1)+B)<=h
 elif v in (35,195,401):
  for c in cs:yield (3 if v==195 else 0),2048+A-(v!=401)-c<=h
 elif v==37:yield 1,(G==g+1)<=h
 elif v==38:
  for x in range(21):
   yield 0,G+22*x<=h;yield 1,x+22*G<=h
 elif v==33:
  for j in range(4):
   for x in range(16):
    if not(x&(8>>j)):yield j,x+(8>>j)*B<=h
 elif v==196:
  # Depends on r only via 1024+r-512b. Two endpoint intervals meet at the threshold.
  for r in set([0,511,*[u for u in (h-1024,h-1023,h-512,h-511)if 0<=u<512]]):
   yield 0,1024+r-512*B<=h
 elif v==400:yield 0,B<=h
 else:raise ValueError(v)
def uniq(a):
 h={};v=[]
 for z in a:
  if z not in h:h[z]=len(h)
  v.append(h[z])
 return np.array(v,dtype='<i4')
def pairs(x,y):
 return uniq((int(a),int(b))for a,b in zip(x,y))
def metrics(a):
 return [int(a.max())+1,int(np.sum(a[1::2]!=a[2::2]))]
def predicate_maps(mode):
 b=co.defaultdict(set);meta0=[]
 for num,(unit,fn,k,g,cs,v,h) in enumerate(tests(mode)):
  sig=set()
  for j,mask in bits(v,h,g,cs):
   assert 0<=h<65535
   if not np.all(mask==mask[0]):sig.add((j,mask.astype(np.uint8).tobytes()))
  for j,u in sig:
   b[unit,j].add(u);b['All',j].add(u)
  meta0.append(dict(mode=mode,unit=unit,fn=fn,reader=k,raw_family=g,field=v,threshold=h,signature_cuts=len(sig)))
 out={}
 for u in ['All',*sorted(set(families))]:
  mat=[]
  for j in reversed(range(4)):
   nxt=mat[0]if mat else np.zeros(U,dtype='i4')
   tests0=sorted(b[u,j])
   cur=uniq([bytes(x)for x in np.frombuffer(b''.join(tests0),dtype='u1').reshape(len(tests0),U).T])if tests0 else np.zeros(U,dtype='i4')
   q=pairs(cur,nxt);mat.insert(0,q)
   assert all(len(set(nxt[q==c]))==1 for c in np.unique(q))
  out[u]=mat
 return out,meta0
def e4maps():
 e,_=sparse();inc=co.defaultdict(list)
 for (c,j,h),w in sorted(e.items()):
  g=F[c]
  names=['All',families[g],'Sig'if g==12 else'Other']
  for k in names:inc[k,j,h].append((c,w))
 out={}
 for name in ['All','Sig','Other',*sorted(set(families))]:
  mat=[]
  for j in reversed(range(4)):
   x=uniq(tuple(inc[name,j,t])for t in labels)
   a=pairs(x,mat[0])if mat else x
   mat.insert(0,a)
  out[name]=mat
 return out
def cond(a,b):
 z=co.defaultdict(set)
 for i,j in zip(a,b):z[int(i)].add(int(j))
 return max(map(len,z.values())),sum(len(x)>1 for x in z.values())
def go():
 e=e4maps();out=[];sig=[];condrows=[];active={}
 def add(tag,data):
  shape=[metrics(v)for v in data];counts=[n for n,y in shape]
  out.append(dict(tag=tag,**{f'classes{j+1}':n for j,n in enumerate(counts)},**{f'bit_sensitive{j+1}':y for j,(n,y)in enumerate(shape)},widths=' '.join(str(lg(n))for n in counts),width=sum(lg(n)for n in counts),radix=lg(math.prod(counts))))
 def merge(name,X,Y):
  for j,(a,b)in enumerate(zip(X,Y)):
   u,v=cond(a,b);i,w=metrics(pairs(a,b))
   condrows.append(dict(test=name,age=j+1,current=metrics(a)[0],extra_alone=metrics(b)[0],combined=i,max_refinements=u,split_classes=v,extra_conditional_bits=lg(u),width_change=lg(i)-lg(metrics(a)[0])))
  add(name,[pairs(a,b)for a,b in zip(X,Y)])
 for k,x in e.items():add('E41-'+k,x)
 assert [metrics(z)[0]for z in e['All']]==[879,720,609,439]
 for m in (508,567):
  q,sg=predicate_maps(m);sig+=sg
  for k,x in q.items():add(f'{m}-{k}',x)
  b=q['All'];active[m]=b
  for u in ['Sig','All']:
   merge(f'{m}+{u}',b,e[u])
  for u in sorted(set(families)):merge(f'{m}+{u}',b,e[u])
  np.array(b,dtype='<u2').tofile(meta/f'classes{m}.dat')
 merge('both',active[508],active[567]);merge('E41-Other+Sig',e['Other'],e['Sig'])
 save('quotients',out);save('conditional',condrows);save('predicates',sig)
 for r in out:
  if 'All'in r['tag']or 'Sig'in r['tag']or r['tag']=='both':print(*r.values())
if __name__=='__main__':go()
