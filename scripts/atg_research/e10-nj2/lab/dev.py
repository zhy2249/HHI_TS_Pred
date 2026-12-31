from train import *
legacy={r['family']:r for r in prev('candidates')}
def static():
 a={}
 for sec in [0,1]:
  for prefix,v in [('base',0),('R',1),('H',2),('Pr',2)]:
   label=prefix+str(sec)
   a[label]=str(v)+' '+str(sec)+(' '+legacy[prefix]['units'] if v==2 else '')
 return a
def param(label,sec):return '3 '+str(sec)+' models/'+label
def unitlist(label):
 f=(models/label).read_text().splitlines();assert int(f[0])==len(f)-1
 m=[]
 for t in f[1:]:
  z=list(map(int,t.split()));assert len(z)==70
  i=z[0]
  assert 0<=min(z[6:])<=max(z[6:])<=15
  m.append((i,z[1:4],z[4],z[5],z[6:]))
 assert len(set(t[0]for t in m))==len(m)
 return m
def schedule(label,arms):
 a=static()
 for name,g in arms:a[name]=param(name,g)
 put(meta/(label+'.list'),''.join(k+' '+v+'\n'for k,v in a.items()))
 run([root/'bin/estimate',L/'work',meta/(label+'.list'),meta/'bvi.list',root/'work'/(label+'.csv')],root,'cost_'+label,4)
 return a
def eval0(label,arms):
 v=rows(root/'work'/(label+'.csv'))
 d=idx(v,'case','task','part');cs=idx(get('bvi'),'case')
 agg=[];subset=[]
 for nm,h in arms.items():
  g=int(h.split()[1]);q0=unitlist(nm) if h.startswith('3')else []
  if q0:
   owner=np.array([q[1]for q in q0],int)
   qcount=','.join(map(str,(owner!=0).sum(0)))
   sh=int(np.sum((owner!=0).sum(1)>1))
  else:qcount='';sh=0
  record=dict(label=nm,group=g,n=len(q0),shared=sh,reads=qcount)
  for phase in [0,1]:
   for cfg in cfgs:
    cases0=[k[0]for k,r in cs.items()if int(r['role']=='bvi_check')==phase and r['cfg']==cfg]
    w={k:max(.45,min(2.5,(75000/int(cs[k,]['events']))**.5))for k in cases0}
    den=sum(w[k]*int(cs[k,]['events'])for k in cases0)
    nmkey=('val'if phase else 'fit')+cfg
    parts=[1,2,3]if g else[0];total=0.
    for j in parts:
     def cost(n):
      return sum(w[k]*float(d[k,str(j),n]['bits'])for k in cases0 if(k,str(j),n)in d)
     diff=1e6*(cost(nm)-cost('R'+str(g)))/den
     total+=diff;subset.append(dict(label=nm,group=g,phase=phase,cfg=cfg,task=j,delta=diff))
    record[nmkey]=total
  record['criterion']=.35*(record['valRA']+record['valLB'])+.3*max(record['valRA'],record['valLB'])
  agg.append(record)
 write(tables/(label+'_dev.csv'),agg);write(tables/(label+'_tasks.csv'),subset)
 for q in sorted(agg,key=lambda x:(x['group'],x['criterion'])):
  print(q['label'],q['shared'],q['reads'],*[round(q[k])for k in ('fitLB','fitRA','valLB','valRA','criterion')])
def go(label,items):
 a=schedule(label,items);eval0(label,a)
if __name__=='__main__':go('pilot',[(r['name'],int(r['bank']))for r in get('dev_training')])
