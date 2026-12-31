from base import *
import numpy as np
def predicates():
 keys={};maps=[];parts=[]
 def norm(expr,r):
  x=re.sub(r'\s+','',expr)
  x=re.sub(r'<<[0-5]\)$',')',x)
  if x.startswith('((')and x.endswith('))'):x=x[1:-1]
  x=x.replace('texture9[','t[').replace('ctx<=','c<=')
  if r['field'].startswith('B'):x=re.sub(r'\bq(\d+)',r'b\1',x)
  elif r['condition']=='E':x='g'+r['group']+':'+x
  else:x=re.sub(r'\bz(\d+)',r'q\1',x)
  return x
 for r in get('dictionary'):
  s=r['expression'].split(' | ');assert len(s)==6
  a=[]
  for j,k in enumerate(s):
   key=norm(k,r);u=keys.setdefault(key,len(keys));a.append(u)
   parts.append(dict(group=r['group'],slot=r['local'],bit=j,atom=u,term=key))
  maps.append(a)
 write(meta/'pred.txt','\n'.join(' '.join(map(str,a))for a in maps)+'\n')
 save('atoms',parts);print('Unique predicate slots',len(keys))
 return np.array(maps)
def go():
 atom=predicates()
 n=len(atom);assert n==354
 rows=get('cuts');L=np.array([float(q['loss'])for q in rows]).reshape(n,64)
 rate=np.array([float(q['active'])for q in rows[::64]])
 group=np.array([int(q['group'])for q in rows[::64]])
 pos=np.array([int(q['tid'])for q in rows[::64]])
 ind=np.arange(n)
 masks=((np.arange(64)[:,None]>>np.arange(6))&1)
 cells=(1<<masks.sum(1));read=(cells>1)
 # A unit's lifetime is the subset of access patterns which need it.
 tags=by(get('tags'),lambda q:int(q['group']))
 total0=0;weight0={}
 for g in set(group):
  frequency=np.array([int(q['count'])for q in tags[g]],dtype=float);frequency/=frequency.sum()
  size=float(next(q['events']for q in rows if int(q['group'])==g))
  total0+=size
  for j in ind[group==g]:
   turn=np.array([(int(t['mask'])>>int(pos[j]))&1 for t in tags[g]])
   weight0[j]=frequency*turn*size
 penalties={'I':0,'P':.000016,'B':.000033,'L':.000061,'T':.000105}
 profiles=[];policy=[]
 for label,price in penalties.items():
  for shared in [0,1]if price else[1]:
   tag=label if shared else label+'0'
   b=L+price*(rate[:,None]*(read[None,:]*2)+40*cells[None,:]*read[None,:])
   best=(b+price*rate[:,None]*masks.sum(1)[None,:]).argmin(1)
   if not price:best[:]=63
   stats={}
   def visit(j,sign):
    key=int(group[j]);on=(weight0[j]>0).astype('i4')
    for u in atom[j][masks[best[j]]>0]:
     edge=(key,u);stats[edge]=stats.get(edge,0)+sign*on
   for j in ind:visit(j,1)
   if shared and price:
    for turn in range(10):
     changed=0
     for j in (ind if turn%2==0 else ind[::-1]):
      prev=best[j];visit(j,-1);key=int(group[j])
      fees=np.array([weight0[j]@(stats.get((key,u),0)==0*np.zeros_like(weight0[j])) for u in atom[j]])
      best[j]=(b[j]+price*(masks@fees)).argmin();visit(j,1)
      changed+=int(best[j]!=prev)
     if not changed:break
   fee=0
   for (g,k),count in stats.items():
    j=ind[group==g][0];freq=np.array([int(v['count'])for v in tags[g]],dtype=float)
    fee+=(freq@(count>0))/freq.sum()*float(next(z['events']for z in rows if int(z['group'])==g))
   terms=int(sum(read[best]));queries=rate@read[best]/total0;independent=(masks[best].sum(1)@rate)/total0
   addresses=int(sum(cells[best]*read[best]));refs=int(masks[best].sum())
   profiles.append(dict(tag=tag,lambda0=price,union=shared,channels=terms,addresses=addresses,bit_ref=refs,global_questions=len(set(atom[masks[best]>0])),predicted_reads=queries,unmerged_tests=independent,shared_tests=fee/total0,sse_cost=L[ind,best].sum()))
   print(tag,terms,addresses,round(queries,2),round(independent,2),round(fee/total0,2),round(L[ind,best].sum()),flush=True)
   policy.extend(dict(tag=tag,group=g,slot=j,mask=z)for g,j,z in zip(group,pos,best))
   write(meta/(tag+'.sel'),' '.join(map(str,best))+'\n')
 save('cut_policy',policy);save('trade',profiles)
if __name__=='__main__':go()
