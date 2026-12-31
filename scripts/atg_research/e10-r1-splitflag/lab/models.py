from base import *
def arm(id,h,s,scope=0,role='candidate',kind=0):
 b0,b1,c=bias(s);na=len(s&ai);nb=len(s&bi);nc=len(s&ci)
 return dict(id=id,short=h,scope=scope,role=role,map=kind,n=len(s),A=na,B=nb,C=nc,weight_B=32*(len(s)+na),trail=int(any(map(trail,s))),inter_short=len(s-set(range(36,52))),intra_short=len(s-ai-set(range(36,52))),inter_long=len(s),intra_long=len(s-ai),bias0=b0,bias1=b1,biasC=c,added=list0(s-ci),removed=list0(ci-s),keys=list0(s))
def emit(meth,path):
 put(path,''.join(' '.join(map(str,[r['id'],r['map'],r['scope'],r['bias0'],r['bias1'],r['biasC'],r['n'],*sorted(fixed(r['keys']))]))+'\n'for r in meth))
def evaluate(deck,tag):
 write(tables/(tag+'_plan.csv'),deck)
 emit(deck,meta/(tag+'.list'))
 run([root/'bin/bvicost',root/'work/bvi.bin',meta/(tag+'.list'),root/'work'/(tag+'.csv')],root/'log',tag)
 details=rows(root/'work'/(tag+'.csv'));cx=idx(details,'method','point')
 obs=get('bvi');ans=[]
 for q in deck:
  r=dict(q)
  for label in ('pick','check'):
   for c in ('LB','RA'):
    pick=[z for z in obs if z['phase']==label and z['cfg']==c and (not q['A']or z['abc']=='1')]
    cost=lambda i,k:float(cx[str(i),k]['bits'])/int(cx[str(i),k]['n'])
    dd=[1e6*(cost(q['id'],z['ordinal'])-cost(3,z['ordinal'])) for z in pick]
    r[label+'_'+c]=stats.mean(dd)
    r[label+'_'+c+'_n']=len(dd);r[label+'_'+c+'_better']=sum(t<0 for t in dd)
  r['order']=stats.mean([r['pick_LB'],r['pick_RA']])+.2*abs(r['pick_LB']-r['pick_RA'])/2
  ans.append(r)
 write(tables/(tag+'_scores.csv'),ans)
 return ans
def refs():return [arm(1,'A',ai,kind=1),arm(2,'B',bi,kind=2),arm(3,'C',ci,kind=3)]

