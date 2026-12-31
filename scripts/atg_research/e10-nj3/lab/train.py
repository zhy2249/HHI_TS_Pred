from layout import *
models=root/'models'
priority=[5,4,2,3,6]
def manifest():
 z=get('bvi');assert len(prior)==137
 for g in priority:
  s=[]
  for k in prior:
   sel=[v for v in z if v['case']==k and int(v['family'])==g]
   assert len(sel)==ntag[g]and len({v['sha']for v in sel})==1
   r=sel[0];q=[k,int(r['role']=='bvi_check'),int(r['cfg']=='RA')]
   for t in range(4):
    a,b=(sel[t]['count'],sel[t]['kept'])if t<ntag[g]else (0,0)
    q.extend([a,b])
   s.append(' '.join(map(str,q)))
  put(meta/f'bvi{g}.list','\n'.join(s)+'\n')
def fit(f,label,n,cap,policy=2,field='fast',smooth=165,balance=0,bits=4,phase='dev',stride=1,rounds=6,seed='greedy',pin=0):
 stem=f'N{f}_{phase}_{label}';dest=models/stem;receipt=dest.with_suffix('.json')
 init=seed if seed in ('greedy','orig')else str(models/seed)
 a=dict(name=stem,f=f,variant=label,n=n,cap=cap,policy=policy,field=field,smooth=smooth,balance=balance,bits=bits,phase=phase,stride=stride,rounds=rounds,seed=seed,exe=sha(root/'bin/fit'),manifest=sha(meta/f'bvi{f}.list'))
 if receipt.is_file():
  q=rd(receipt);assert all(q[k]==v for k,v in a.items())and q['model']==sha(dest),stem
  return q
 args=[root/'bin/fit',root/'raw',f,int(phase=='final'),stride,n,cap,bits,policy,field,smooth,balance,rounds,init,dest]
 r=run(args,root,'fit_'+stem,pin)
 count=int((root/('fit_'+stem+'.log')).read_text().split()[1])
 b=dict(**a,model=sha(dest),events=count,**r);put(receipt,b);log(stem,count,round(r['cpu'],1),r['kib']);return b
short={2:30,3:22,4:10,5:4,6:26}
def pilots(g):
 n=budgets[g] if g!=6 else 34;cap=short[g]if g in (4,5)else n
 bits=8 if g in (4,5)else 4
 v={'M':(n,cap,2,'fast',bits,0),'Wide':(n,n,2,'fast',bits,0),'Plain':(n,cap,2,'plain',bits,0),'Rare':(n,cap,2,'fast',bits,1),'Hist':(n,cap,2,'full',bits,0)}
 if g in (2,3):v={k:r for k,r in v.items()if k in ('M','Hist','Rare')}
 if g==6:v={'M':v['M'],'Big':(46,46,2,'fast',4,0),'Small':(24,24,2,'fast',4,0),'Rare':v['Rare']}
 low={5:(6,4),4:(12,8),2:(18,18),3:(14,14),6:(20,20)}
 v['Light']=(*low[g],2,'fast',bits,0)
 if g==4:v['Axis']=(18,10,2,'local',8,0)
 return v
def first():
 manifest();a0=[]
 def lane(sub,pin):
  out=[]
  for g in sub:
   for name,(n,cap,k,field,bits,bal) in pilots(g).items():
    out.append(fit(g,name,n,cap,policy=k,field=field,balance=bal,bits=bits,phase='select',stride={2:3,3:3,4:4,5:5,6:5}[g],rounds=3,pin=pin))
  return out
 with cf.ThreadPoolExecutor(2)as th:
  a=th.submit(lane,[5,2,3],0);b=th.submit(lane,[4,6],4);q=a.result()+b.result()
 write(tables/'proposals.csv',q)
if __name__=='__main__':first()
