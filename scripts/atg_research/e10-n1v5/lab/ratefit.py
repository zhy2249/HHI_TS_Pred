from fit import *
from streams import count
import math,numpy as np
def reweight(g):
 ss=[q.copy()for q in read('shards')if int(q['bank'])==g]
 for q in ss:
  q['bits']=count(Path(bvi[q['case']]['file']).read_bytes())
 # d log R / d R = 1/R. Keep within-point sampling correction and per-config balance.
 n=sum(int(q['n'])for q in ss)
 for a0 in ('cost','blend','clip'):
  w=np.zeros(n,dtype='f4')
  for role0 in ('fit','dev'):
   r=[q for q in ss if q['role']==role0]
   for cfg in cfgs:
    u=[q for q in r if q['cfg']==cfg];med=stats.median(x['bits']for x in u)
    for x in u:
     a=med/x['bits'];raw=int(x['total'])/int(x['n'])
     v0=raw*min(8,max(.125,a))
     x[a0]=v0 if a0=='cost'else math.sqrt(v0*float(x['weight'])) if a0=='blend' else raw*min(5,max(.2,a))**.5
    denom=sum(q[a0]*int(q['n'])for q in u)
    for x in u:
     x[a0]*=.5*sum(int(q['n']) for q in r)/denom
     b=int(x['first']);w[b:b+int(x['n'])]=x[a0]
  assert min(w)>0
  sub=a0+str(g);w.tofile(models/('w'+sub))
  for y in ('n','data','teacher','finalteacher'):
   f=models/(y+sub)
   if not f.is_file():os.link(models/(y+str(g)),f)
 return ss
def use(label,g,pin):
 orig={'Revalue':'Fresh','Rate':'Fresh','Mix':'Fresh','Coverage':'Fresh','Shared':'Fresh','Reg':'Fresh','Fine':'Plus','Smooth':'Fresh','Weighted':'Deep'}[label]
 style={'Revalue':'cost','Rate':'cost','Mix':'blend','Coverage':'clip','Shared':'blend','Reg':'blend','Fine':'blend','Smooth':'cost','Weighted':'cost'}[label]
 pack=label in ('Revalue','Reg')
 folder=root/'work'/(label+str(g));folder.mkdir(exist_ok=True)
 old=(root/'work'/f'{orig}{g}'/'in').read_text().splitlines()
 opts=old[0].split();opts[0]=style+str(g);n=int(old[1]);ops=old[2:2+n]
 extra=[]
 if pack:
  kk=rd(models/f'{orig}{g}a.json')
  extra=[' '.join(str(ops.index(f"{spec[j]} {u}"))for j,u in row['tests'])for row in kk['tables']]
  opts[6]='-1'
 if label=='Shared':opts[6]=str([104,91][g])
 if label in ('Reg','Smooth'):opts[-2:]=['15','2.75']
 variants=('a','h')
 data='\n'.join([' '.join(opts),str(n),*ops,*extra,*[' '.join(map(str,params[u]))for u in variants]])+'\n'
 inp=folder/'in';dest=folder/'out';put(inp,data)
 key=dict(data=sha(inp),exe=sha(bin0/'train5'),weights=sha(models/('w'+opts[0])))
 if (folder/'done.json').exists():
  info=rd(folder/'done.json');assert info['id']==key;return info['rows']
 v=run([bin0/'train5',inp,dest],root,'log/'+label+str(g),pin)
 src0=iter(dest.read_text().splitlines());res=[]
 for w in variants:
  typ,rounds,mix,rate,delta,tr,nt=next(src0).split()
  rows0=[];bias=0
  for i in range(int(opts[3])):
   vals=list(map(int,next(src0).split()));assert len(vals)==78
   bias+=vals[1];cuts=[[int(fd[k]['field']),b]for k,b in zip(vals[2:14:2],vals[3:14:2])]
   rows0.append(dict(tests=cuts,unit=vals[0],weights=vals[14:]))
  n0=label+str(g)+w
  put(models/(n0+'.json'),dict(g=g,bias=bias,tables=rows0))
  res.append(dict(name=label,axis=g,sub=w,key=n0,weight=style,structure='retained'if pack else'new',soft_value=mix,dev_gain=delta,cpu=v['cpu'],peak=v['kib']))
  log(n0,delta)
 put(folder/'done.json',dict(id=key,rows=res))
 return res
if __name__=='__main__':
 write(tables/'reweight.csv',reweight(0)+reweight(1))
 tasks=[(k,g)for k in ('Revalue','Mix','Rate','Coverage','Shared','Reg','Fine','Smooth','Weighted')for g in range(2)]
 def lane(i):return sum([use(*t,2*i)for t in tasks[i::5]],[])
 with cf.ThreadPoolExecutor(5)as pool:ar=sum(pool.map(lane,range(5)),[])
 write(tables/'development3.csv',sorted(ar,key=lambda v:v['key']))
 log('complete',len(ar))
