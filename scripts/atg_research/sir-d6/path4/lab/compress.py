from four import *
from math import sqrt
caps=(1,4,16,64,8,8,16)
def learn():
 counts=Counter((v['cfg'],v['seq']) for v in co.values()if v['part']=='train')
 keys=sorted(counts)
 nt=Counter(k[0]for k in keys)
 address={v['i']:(keys.index((v['cfg'],v['seq'])),100./int(v['bits'])/counts[v['cfg'],v['seq']]) for v in co.values()if v['part']=='train'}
 v=defaultdict(lambda:[0.]*len(keys))
 with (tb/'tune.csv').open()as f:
  next(f)
  for line in f:
   i,t,h,a,b,n,z=line.split(',');p,w=address[i]
   v[int(t),int(h),int(a),int(b)][p]+=w*float(z)
 par=[];avail=defaultdict(lambda:{0:(0.,(-1,0,0))})
 for (t,h,a,b),arr in v.items():
  y={}
  for cfg in ('LB','RA'):
   l=[x for j,x in enumerate(arr)if cfg==keys[j][0]]
   u=mean(l);std=sqrt(sum((x-u)**2 for x in l)/(len(l)-1)/len(l))
   y[cfg]=u;y[cfg+'_se']=std
  val=.5*sum(y[c]-.5*y[c+'_se']for c in ('LB','RA'))
  item=(val,(h,a,b));size=caps[a]
  if min(y['LB'],y['RA'])>0 and val>0:
   avail[t][size]=max(avail[t].get(size,(0.,(-1,0,0))),item)
  par.append(dict(t=t,feature=h,layout=a,shift=b,amount=size,utility=val,**y))
 export('utility',sorted(par,key=lambda z:-z['utility']))
 dp={0:(0.,[])}
 for t in range(49):
  ids={}
  for base,(value,s0)in dp.items():
   for size,(reward,knob)in avail[t].items():
    if base+size>512:continue
    nd=(value+reward,s0+[knob]);u=base+size
    if u not in ids or ids[u]<nd:ids[u]=nd
  dp=ids
 knobs=[];out=[]
 def add(name,s,n):
  h0=0;v=[]
  for t,(f,code,b)in enumerate(s):
   row=(f,code,b,h0)
   v.append('{'+','.join(map(str,row))+'}')
   if f>=0:
    out.append(dict(version=name,task=t,id=f,layout=code,shift=b,start=h0,size=caps[code]))
    h0+=caps[code]
  assert h0==n
  knobs.append('constexpr Plan4 '+name+'={'+str(n)+',{\n '+',\n '.join(v)+'\n}};\n')
 add('Zero',[(-1,0,0)]*49,0)
 for budget in [16,32,64,128,256,384,512]:
  n=max((n for n in dp if n<=budget),key=lambda n:dp[n][0])
  value,s=dp[n]
  print('DP',budget,n,round(value,6),sum(k[0]>=0 for k in s),s[-1])
  add('Map'+str(budget),s,n)
 for h,name in [(2,'Band4'),(3,'Band8')]:
  add(name,[(-1,0,0)]*48+[(10,h,11)],caps[h])
 put(srcdir/'options.hpp','#pragma once\nnamespace a4x {\nstruct Pick{int id,layout,shift,off;};\nstruct Plan4{int n; Pick rule[49];};\n'+''.join(knobs)+'}\n')
 export('assign',out)
if __name__=='__main__':learn()
