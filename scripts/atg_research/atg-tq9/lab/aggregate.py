from base import *
SC=[('Q',list(range(6))),('fit',ids('learn')),('select',ids('select')),('LB8',ids('eval')[:-1]),('RA1',ids('eval')[-1:]),('LB21',[i for i in range(6,32)if rows[i]['cfg']=='LB']),('RA5',[i for i in range(6,32)if rows[i]['cfg']=='RA'])]
def avg(t,k):return np.mean([float(r[k])for r in t])
def total(t,k):return sum(float(r[k])for r in t)
def aggregate():
 p=read(T/'points.csv');z=read(T/'sensitivity.csv');c=read(T/'budget.csv');G=read(T/'gscore.csv');wg=read(T/'wide.csv');D=read(T/'effects.csv'); f=read(T/'free.csv')
 parts=[];sett=[];ops=[]
 for group,idx in SC:
  u=[p[i]for i in idx];s=[c[i]for i in idx];a=[D[i]for i in idx]
  choose=lambda d:[v for v in d if int(v['i'])in idx]
  x=choose(G);w=choose(wg);y=choose(f);r=choose(z)
  parts.append(dict(scope=group,windows=len(idx),tu=int(total(u,'tu')),slots=int(total(u,'slots')),bits=int(total(u,'whole_bits')),pooled=100*total(u,'delta_bits')/total(u,'whole_bits'),**{k:avg(u,k)for k in ['gain','paid','first','rest','rate','dist','oldfixed','research','intra','inter','A','locked','positive','negative']},**{k:avg(a,k)for k in ['gen','grid','interaction']},G2=avg([t for t in x if t['rate']=='occ'and t['style']=='1'],'G2'),changed=total(u,'tuswitch')/total(u,'tu'),free=avg([v for v in y if v['model']=='B'and v['tax']=='1'and v['policy']=='2'],'gain') if [v for v in y if v['tax']=='1']else 0))
  ops.append(dict(scope=group,**{k:int(total(s,k))for k in s[0]if k!='i'},genpct=100*(total(s,'newcalc')/total(s,'oldcalc')-1),extpct=100*(total(s,'newext')/total(s,'oldext')-1)))
  for m in r[:13]:
   x=[k for k in r if all(k[c]==m[c]for c in ('price','rho','trust','style'))]
   assert len(x)==len(idx)
   sett.append(dict(group=group,**{k:m[k]for k in ('price','rho','trust','style')},A=avg(x,'A'),B=avg(x,'B')))
  print(group, np.round(list(parts[-1].values())[5:],6))
  print('ops',np.round(list(ops[-1].values())[-2:],4),'range',min(float(r['gain'])for r in u),max(float(r['gain'])for r in u))
  if w:
   y=[t for t in w if t['split']=='all']
   print('full',int(total(y,'tu')),np.round([avg(y,k)for k in ['B','Bpost','support','G0','G1','G2']],5))
 write('summary',parts);write('ops',ops);write('stress',sett)
 print('scope kappa', [round(avg(read(T/'matched.csv')[0::5],kh),6)for kh in ['sameSource','differentSource']])
 for p in ('all','near'):
  x=[u for u in read(T/'risk.csv')if u['tag']==p]
  print(p,total(x,'n'),total(x,'weight'),[round(np.average([float(q[j])for q in x],weights=[float(q['weight'])for q in x]),6) for j in ('wrong','selected','win','wrongfee','sign','pred','ifpicked')])
 print('graph',sum(r['classes']=='4' and r['reachable']=='4'for r in read(T/'graphs.csv')))
if __name__=='__main__': aggregate()
