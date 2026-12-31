import screen as sc
from bank import *
def enums():
 sc.load();G=sc.ub[:,144,:144];H=sc.ub[:,:144,:144]
 shape=np.array([sc.vmask(banks0[int(j!=0)][2]) for j in range(4)])
 def plan(tasks,domain,code):
  sel=np.zeros_like(shape);sel[tasks]=shape[tasks]
  if code=='free' or code=='noHist':
   for j in tasks:sel[j]=sc.vmask(start[j]&domain)
  if code in ('ct','prune'):sel[tasks]=shape[tasks]
  if code=='floor':sel[:]=0
  exists=np.zeros_like(sel);exists[np.ix_(tasks,sorted(domain))]=1
  sel*=exists;g0=G+np.einsum('ijk,ik->ij',H,sel-shape)
  diag=H.diagonal(axis1=1,axis2=2)/2
  def relax():
   for _ in range(400):
    delta=(1.-2*sel)*g0+diag
    z=np.where(exists>0,delta,1e15)
    j,t=np.unravel_index(z.argmin(),z.shape)
    if z[j,t]>-1e-7:return
    g0[j]+=H[j,:,t]*(1.-2*sel[j,t]);sel[j,t]=1.-sel[j,t]
  relax()
  ans={}
  for rep in range(len(domain)):
   take=sel.sum(axis=0)>0;physical=int(take.sum())
   if physical==0:break
   ans[physical]=[set(map(int,np.flatnonzero(x)))for x in sel]
   a=np.where(take,((diag-g0)*sel).sum(axis=0),np.inf)
   t=a.argmin()
   g0[:]-=H[:,:,t]*sel[:,t,None]
   exists[:,t]=0;sel[:,t]=0
   relax()
  return ans
 raw=get('local');best={}
 def parse0(j,cap):
  r=[t for t in raw if int(t['task'])==j and 0<int(t['n'])<=cap and t['name']not in ('A','B')]
  return min(r,key=lambda t:float(t['objective']))
 caps={'H':[44,36,36,36],'B':[30,26,26,26],'L':[15,12,12,12]}
 start=[parse(parse0(j,90)['keys']) for j in range(4)]
 deck=[];lookup={}
 def reg(j,x):
  k=(j,keystr(x))
  if k not in lookup:
   lookup[k]=len(deck);orig=next((z for z,m in enumerate(banks0[int(j!=0)],1)if m==x),4) if x else 0
   deck.append(dict(**record(j,x,orig),name='P%03d'%(len(deck))))
  return lookup[k]
 for j in range(4):
  reg(j,set())
  for a in banks0[int(j!=0)]:reg(j,a)
 for name0,bs in caps.items():best[name0]=[reg(j,parse(parse0(j,b)['keys']))for j,b in enumerate(bs)]
 for k in ('U6','T9'):
  best[k]=[reg(j,parse(next(z['keys']for z in oldtab('all_modes')if z['short']==k))if j==0 else banks0[1][2])for j in range(4)]
 opts=[]
 for side,active in enumerate(([0],[1,2,3])):
  a,b,c=banks0[side]
  low={i for i in b if not ntrail[i]}
  for code,domain in [('full',a|b|c),('free',a|b|c),('noHist',a|low|c),('ac',a|c),('prune',c),('bc',b|c),('floor',a|b|c)]:
   d0=plan(active,domain,code)
   for limit0,q in sorted(d0.items()):
    if not ((12 if side==0 else 10)<=limit0<=(39 if side==0 else 43)):continue
    if limit0 not in ([12,13,14,15,16,17,18,20,22,24,25,26,27,28,29,30,31,32,33,34,36,38] if side==0 else [10,11,12,13,14,15,16,17,18,20,22,23,24,25,26,27,28,29,30,31,32,34,36,38,40,42]):continue
    if any(len(q[j])<3 for j in active):continue
    arms=tuple(reg(j,q[j])for j in active)
    opts.append(dict(side=side,family=code,physical=limit0,arms=' '.join(map(str,arms))))
  for label,pp in best.items():
   arms=[pp[j]for j in active]
   opts.append(dict(side=side,family=label,physical=len(set.union(*[parse(deck[j]['keys'])for j in arms])),arms=' '.join(map(str,arms))))
 w0=[];flags=set()
 for r in opts:
  k=r['side'],r['arms']
  if k not in flags:flags.add(k);w0.append(r)
 write(tables/'union_proposals.csv',w0)
 put(meta/'independent.json',best)
 write(meta/'bank_inputs.csv',deck)
 print('deck',len(deck),'sides',cc.Counter(x['side']for x in w0),best,flush=True)
def evaluate():
 x=rows(meta/'bank_inputs.csv')
 for r in x:
  for k in r:
   if k not in ('name','keys'):r[k]=int(r[k])
 test(x,'joint_score')
def choose():
 x=get('joint_score');p=rd(meta/'independent.json')
 def summ(arms):
  banks=[x[j] for j in arms];s=set.union(*[parse(t['keys'])for t in banks])
  y=dict(arms=' '.join(map(str,arms)),n=len(s),bytes=32*(len(s)+sum(i<40 for i in s)),peak=max(int(t['n'])for t in banks),hist=int(any(ntrail[i]for i in s)),reads=sum(float(t['reads'])*[.503,.135,.197,.165][j]for j,t in enumerate(banks)),size=' '.join(t['n']for t in banks))
  for q in ('fitLB','fitRA','checkLB','checkRA'):y[q]=sum(float(t[q])for t in banks)
  z=[.67*y['fit'+c]+.33*y['check'+c]for c in cfgs]
  y['loss']=.35*sum(z)+.30*max(z)
  return y
 opts=get('union_proposals')
 each=[[(t['family'],list(map(int,t['arms'].split()))) for t in opts if int(t['side'])==s]for s in (0,1)]
 pool=[dict(first=a,other=b,**summ(u+v))for a,u in each[0]for b,v in each[1]]
 picked=dict(p)
 def best(name,cap,hist=True,storage=99999,cost=100,peak=144):
  ar=[r for r in pool if r['n']<=cap and r['bytes']<=storage and r['hist']<=int(hist) and r['reads']<=cost and r['peak']<=peak]
  if not ar:return
  a=min(ar,key=lambda e:e['loss'])
  picked[name]=list(map(int,a['arms'].split()))
 best('JH',144);best('J56',56);best('JB',56,False,cost=28.05)
 best('M56',56,False,56*32,cost=28.05)
 best('J40',40,False,cost=21)
 best('JL',28,False,cost=14)
 best('M28',28,False,28*32,cost=14)
 best('J24',24,False,cost=12)
 def find(j,src):
  return next(i for i,q in enumerate(x)if int(q['task'])==j and int(q['kind'])==src)
 for z in (1,2,3):picked['R-'+'ABC'[z-1]]=[find(j,z)for j in range(4)]
 vals0=[dict(plan=name,**summ(z))for name,z in picked.items()]
 put(meta/'chosen.json',picked);write(tables/'selection.csv',vals0)
 for t in vals0:print(t['plan'],t['arms'],'=',t['size'],'→',t['n'],t['bytes'],t['hist'],round(t['reads'],1),*[round(t[k])for k in ['fitLB','fitRA','checkLB','checkRA','loss']])
 write(tables/'frontier.csv',[dict(cap=b,**min([r for r in pool if r['n']<=b],key=lambda u:u['loss']))for b in range(22,81)if any(r['n']<=b for r in pool)])
if __name__=='__main__':enums();evaluate();choose()
