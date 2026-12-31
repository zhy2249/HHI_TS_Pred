from basis import *
models=root/'models'
def model(tag):
 lines=(models/tag).read_text().splitlines()
 f,cap,wb,n=map(int,lines[0].split())
 tx=[list(map(int,l.split()))for l in lines[1:]]
 assert len(tx)==n and 0<n<=budgets[f]and 0<cap<=short[f]and cap<=n
 assert len({t[0]for t in tx})==len(tx)
 assert all(len(t)==71 and 0<=min(t[7:])<=max(t[7:])<(1<<wb)and 0<=t[0]<capwidth[f] and any(t[1:5])for t in tx)
 assert n*wb<=budgets[f]*bits[f]
 return f,cap,wb,tx
def train(f,name,phase,n,cap,policy,field,smooth,wb,balance,seed,core,passes=5,stride=1):
 stem=f'{axis[f]}_{phase}_{name}';dest=models/stem;flag=dest.with_suffix('.json')
 q=dict(name=stem,f=f,variant=name,phase=phase,n=n,cap=cap,policy=policy,field=field,smooth=smooth,wb=wb,balance=balance,seed=seed,stride=stride,passes=passes,fit=sha(root/'bin/fit'),source=sha(meta/f'bvi{f}.list'))
 if flag.exists():
  x=rd(flag);assert all(x[k]==v for k,v in q.items())and x['model']==sha(dest)
  return x
 init=seed if seed in ('greedy','orig')else str(models/seed)
 a=[root/'bin/fit',root/'wire',f,int(phase=='final'),stride,n,cap,wb,policy,field,smooth,balance,passes,init,dest]
 v=run(a,root,'fit_'+stem,core)
 count=int((root/('fit_'+stem+'.log')).read_text().split()[1])
 x=dict(**q,samples=count,model=sha(dest),**v);model(stem);put(flag,x);log(x['name'],count,round(v['cpu'],1),v['kib']);return x
def config(f):
 n=budgets[f];s=short[f];b=bits[f]
 v={'Joint':(n,s,2,'fast',130,b,0),'Legacy':(n,s,2,'plain',130,b,0),'Common':(n,s,0,'fast',130,b,0),'Grouped':(n,s,6,'fast',130,b,0),
   'Fine':(n,s,2,'fast',36,b,0),'Smooth':(n,s,2,'fast',350,b,0),'Positive':(n,s,4,'fast',130,b,0),
   'Light':((7 if f==2 else 12),(5 if f==2 else 12),2,'fast',130,b,0),
   'Tiny':((5 if f==2 else 8),(4 if f==2 else 8),2,'fast',130,b,0),
   'Balance':(n,s,2,'fast',115,b,1),
   'Precision':((10 if f==2 else 9),(6 if f==2 else 9),2,'fast',130,12-b,0),
   'Private':(n,s,3,'fast',130,b,0)}
 if f==2:v['Rare']=(9,6,2,'local',140,b,0)
 if f==3:v['Position']=(n,s,7,'fast',95,b,0)
 return v
def lane(f,cpu):
 v=[];steps=[]
 for label,args in config(f).items():
  n,cap,policy,field,smooth,wb,balance=args
  m=train(f,label,'design',*args,'greedy',cpu,2,5 if f==2 else 3);steps.append(m)
  v.append(train(f,label,'dev',*args,m['name'],cpu))
 for label,k in [('Original',0),('Redirect',2)]:
  v.append(train(f,label,'dev',budgets[f],short[f],k,'C',130,bits[f],0,'orig',cpu))
 write(tables/f'screen{f}.csv',steps)
 write(tables/f'dev{f}.csv',v)
 return steps,v
def go():
 with cf.ThreadPoolExecutor(2)as th:
  a=th.submit(lane,2,0);b=th.submit(lane,3,4)
  v,w=a.result();l,r=b.result()
 write(tables/'screen.csv',v+l);write(tables/'dev.csv',w+r)
if __name__=='__main__':go()
