from quotient import *
from collections import deque
def benefits():
 z,_=sparse();q={}
 for i in range(4):
  fn='table'+str(i)+'.txt'
  if not (meta/fn).exists():shutil.copyfile(e4/'scripts/atg_e4/freeze'/fn,meta/fn)
  for l in (meta/fn).read_text().splitlines():
   j,c,k,w,v,g,h,n=l.split()
   h0=int(c),int(j),int(k)
   assert int(j)==i and h0 in z and z[h0]==int(w) and h0 not in q
   q[h0]=int(round(float(v)*1000000))
 assert len(q)==len(z)
 return q
# Exact integral optimum for reserved common symbols and one private interval per surviving token.
def solve(first,values,B):
 hops=len(B);s=hops+1;end=s+1
 ids=sorted(k for k in first if max(values[k][first[k]:],default=0)>0)
 g=[[]for j in range(end+1+len(ids))]
 def arc(i,j,n,cost):
  x=[j,n,cost,None];y=[i,0,-cost,x];x[-1]=y;g[i].append(x);g[j].append(y);return x
 total=0
 for j in range(hops+1):
  diff=(B[j]if j<hops else 0)-(B[j-1]if j else 0)
  if diff>0:arc(s,j,diff,0);total+=diff
  if diff<0:arc(j,end,-diff,0)
  if j<hops:arc(j,j+1,B[j],0)
 choices=[]
 for i,k in enumerate(ids,end+1):
  b=first[k];arc(b,i,1,0);price=0
  for d in range(b,hops):
   v=values[k][d];price+=v
   if v>0:choices.append((k,d+1,arc(i,d+1,1,-price)))
 def path(all0=False):
  dist=[0 if all0 else 10**20]*len(g);dist[s]=0
  back=[None]*len(g);q=deque(range(len(g))) if all0 else deque([s])
  here=set(q);steps=0
  while q:
   a=q.popleft();here.remove(a)
   for p in g[a]:
    b,cap,c,_=p
    if cap>0 and dist[b]>dist[a]+c:
     dist[b]=dist[a]+c;back[b]=(a,p);steps+=1
     if b not in here:q.append(b);here.add(b)
     assert steps<2000000
  return dist,back
 val=0
 while total:
  dist,back=path();assert dist[end]<10**20
  n=total;b=end;edges=[]
  while b!=s:
   b,x=back[b];n=min(n,x[1]);edges.append(x)
  assert n>0
  for x in edges:x[1]-=n;x[3][1]+=n
  total-=n;val-=n*dist[end]
 d,_=path(True)
 assert all(c+d[i]>=d[j]for i,v in enumerate(g)for j,n,c,_ in v if n)
 depth=first.copy()
 for k,b,x in choices:
  if not x[1]:assert depth[k]==first[k];depth[k]=b
 assert sum(sum(values[k][first[k]:depth[k]])for k in first)==val
 assert all(sum(first[k]<=i<depth[k]for k in first)<=B[i]for i in range(hops))
 return depth
def check():
 from random import Random
 seed=Random(1705)
 for it in range(120):
  n=seed.randrange(1,7);J=seed.randrange(1,5)
  start={i:seed.randrange(J+1)for i in range(n)}
  price={i:[seed.randrange(30)for j in range(J)]for i in range(n)}
  limit=[seed.randrange(n+1)for j in range(J)]
  res=solve(start,price,limit);s=sum(sum(price[k][:res[k]])for k in start)
  best=0
  for dep in itertools.product(*(range(j,J+1)for j in start.values())):
   if all(sum(start[k]<=i<dep[k]for k in start)<=limit[i]for i in range(J)):
    best=max(best,sum(sum(price[k][:dep[k]])for k in start))
  assert s==best
def counts0(q,items):
 # Recompute the exact union of the actual surviving queries, allowing further merges.
 rows=co.defaultdict(list);out=[]
 for (c,j,h),w in sorted(items.items()):rows[j,h].append((c,w))
 for j in reversed(range(4)):
  v=[(b,*rows[j,int(h)])for h,b in zip(labels,q[j])]
  if out:v=[(x,y)for x,y in zip(v,out[0])]
  cur=uniq(v);out.insert(0,cur)
 for a,b in zip(out,out[1:]):
  dic={}
  for x,y in zip(a,b):assert dic.setdefault(x,y)==y
 return [int(m.max()+1)for m in out],out
def experiment():
 check();benefit=benefits();edges,_=sparse()
 q0=[np.fromfile(meta/f'classes{m}.dat',dtype='<u2').reshape((4,U))for m in (508,567)]
 base0=[pairs(x,y)for x,y in zip(*q0)]
 widths=[lg(int(max(v))+1) for v in base0];assert widths==[12,9,9,8]
 counts0s=[int(max(v))+1 for v in base0];avail=[(1<<w)-n for w,n in zip(widths,counts0s)]
 single=[np.bincount(v)[v]==1 for v in base0]
 first={int(h):sum(bool(u[i])for u in single)for i,h in enumerate(labels)}
 assert all(first[int(h)]==next((j for j in range(4)if not single[j][i]),4)for i,h in enumerate(labels))
 out=[];kept=[];stats0=[];trace=[]
 for name,kind,cap,limit in [('all','all',4608,None),('pure','all',4608,[0]*4),('unshared','all',4608,avail),('common','all',4608,avail),('sig','sig',465,None),('sig38','sig',465,avail),('sig_free','sig',465,[0]*4),('sig1','sig1',465,avail),('sig12','sig12',465,avail),('select','select',4608,avail),('compact','select',1024,avail),('mini','select',512,avail),('budget','all',1024,avail),('room','all',4608,[avail[0],1024-counts0s[1],avail[2],512-counts0s[3]])]:
  cand=[]
  for k in edges:
   c,j,h=k
   if kind.startswith('sig')and F[c]!=12:continue
   if kind=='sig1'and j:continue
   if kind=='sig12'and j>=2:continue
   if kind=='select'and families[F[c]]not in ('N04','N07','N08')and F[c]!=12:continue
   cand.append(k)
  weight=lambda k:benefit[k]*(4 if F[k[0]]==12 else 1)
  cand=sorted(cand,key=lambda q:(-weight(q),q))[:cap]
  values={k:[0]*4 for k in first}
  for k in cand:values[k[2]][k[1]]+=weight(k)
  begin=first if name!='unshared'else{k:0 for k in first}
  depths=solve(begin,values,limit)if limit is not None else{k:4 for k in first}
  items={z:edges[z] for z in cand if z[1]<depths[z[2]]}
  charged=[sum(begin[h]<=j<depths[h]for h in begin)for j in range(4)]
  widths1,classes=counts0(base0,items)
  if limit is not None:assert all(w<=n+v for w,n,v in zip(widths1,counts0s,charged))
  saved=sum(weight(k)for k in items);gross=sum(weight(k)for k in cand)
  out.append(dict(method=name,pool=kind,available=len(cand),records=len(items),targets=len(set(k[0]for k in items)),rows=len(set(k[:2]for k in items)),weighted_prior_kept=100*saved/gross,first_ambiguous=' '.join(map(str,charged))if limit is not None else'',sizes=' '.join(map(str,widths1)),bits=sum(map(lg,widths1)),radix=lg(math.prod(widths1)),sig_records=sum(F[k[0]]==12 for k in items)))
  print(name,len(items),[lg(n)for n in widths1],round(100*saved/gross,2),flush=True)
  if name in ('common','sig38','compact'):np.array(classes,dtype='<u2').tofile(meta/(name+'.dat'))
  trace.extend(dict(method=name,token=h,free=begin[h],end=depths[h])for h in begin if any(values[h]))
  kept+= [f'{name} {len(items)}\n']+[f'{c} {j} {h} {v}\n'for (c,j,h),v in sorted(items.items())]
  for u in sorted(set(families)):
   z=[k for k in items if families[F[k[0]]]==u]
   stats0.append(dict(method=name,unit=u,records=len(z),retained_mass=sum(weight(k) for k in z)/1e6))
 save('lifetimes',out);save('kept',stats0);save('ages',trace)
 write(meta/'keep.txt',''.join(kept));print('checked 120 optimums',avail)
if __name__=='__main__':experiment()
