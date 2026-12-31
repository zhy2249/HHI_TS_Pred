from init import *
def avg(q,k):return float(np.mean([float(r[k])for r in q]))
def total(q,k):return sum(float(r[k])for r in q)
def get(x):return read(out/(x+'.csv'))
def tab():
 v=get('points');c=get('cross');a=get('contrast_axes');e=get('visible');s=get('contrast')
 n=get('mass');r=get('coverage');areas=get('enum')
 h=[];w=[];j=[]
 for name,ii in groups().items():
  select=lambda z:[t for t in z if int(t['i'])in ii]
  F=lambda z,m:[t for t in select(z)if t['model']==m]
  gain=F(v,'R4');C=F(s,'R4');u=F(a,'R4')
  marks=select(e)
  j.append(dict(scope=name,joint=avg(gain,'percent'),noJoint=avg(C,'solo'),order=avg([x for x in u if x['kind']=='oldRefit'],'extra'),same=avg([x for x in u if x['kind']=='sameOld'],'extra'),**{'early'+b:avg([x for x in marks if x['part']==b],'diff')for b in 'ASMG'},**{'naive'+str(k):avg([x for x in select(areas)if int(x['N'])==k],'gain2')for k in [2,3,4,8]}))
  for kind in ['R2','R4','R6']:
   z=F(v,kind);cv=F(c,kind);a0=F(n,kind)
   h.append(dict(scope=name,model=kind,points=len(z),positive=sum(float(t['net24'])>0 for t in z),target=sum(float(t['net24'])>=.20 for t in z),gross=avg(z,'percent'),net24=avg(z,'net24'),net48=avg(z,'net48'),OOF=avg(cv,'paid')if cv else '',pooled=100*(total(z,'difference')-24*len(z))/total(z,'bits'),alterations=total(z,'changed'),worst= min(float(t['net24'])for t in z),best=max(float(t['net24'])for t in z),rho=(total(z,'difference')-24*len(z)-.002*total(z,'bits'))/total(a0,'packet'),fee48=total(a0,'fee48')))
 for i,t in enumerate(source()):
  row=dict(i=i,scope=t['role'],title=t['title'],group=t['group'],category=t['category'],start=t['start'],frames=t['frames'],qp=t['qp'],reference_bits=t['bits'])
  for kind in ['R2','R4','R6']:
   z=next(q for q in v if q['model']==kind and q['i']==str(i));row[kind]=z['net24']
   if kind=='R4':
    for k in ['percent','A','S','M','G','first','later','net48']:row[k]=z[k]
   if i<28:row[kind+'cv']=next(q['paid']for q in c if q['model']==kind and q['i']==str(i))
   else:row[kind+'cv']=''
  w.append(row)
 write('comparison',h);write('ablation',j);write('window',w)
 y=[]
 for keys,idx in [('title',range(10)),('qp',[22,27,32,37])]:
  for index in idx:
   z=[q for q in w if (int(q['group'])==index if keys=='title'else q['i']<28 and int(q['qp'])==index)]
   y.append(dict(by=keys,key=z[0]['title']if keys=='title'else str(index),start=z[0]['start']if keys=='title'else '',num=len(z),**{k:avg(z,k)if z[0][k]!='' else ''for k in ['percent','R2','R4','R6','R4cv','R6cv','A','S','M','G','first','later']}))
 write('breakdown',y)
def tests():
 x=source()
 assert len(x)==40 and len(set(t['case']for t in x))==40
 c=get('coverage');b=get('mass');m=read(data/'alignment.csv');a=get('points')
 for name in ('ctx','pc'):
  p=np.load(data/f'{name}.npy').sum(0)
  assert not (p!=0).all(0).any()
 for label in ['confirmed','confirmed6']:
  w=get(label);assert len(w)==40 and sum(int(t['match'])for t in w)==24052305 and all(t['match']==t['all']for t in w)
 assert total(m,'matched')==total(m,'tu')==324102
 assert total(c,'tu')==647972
 for t in b:
  v=next(q for q in a if t['i']==q['i']and q['model']==t['model'])
  assert abs(float(t['delta'])-float(v['difference']))<1e-5
  assert int(t['oldBins'])==sum(k*int(t[f'n{k}'])for k in range(1,5))
 for t in a:
  g=float(t['percent'])
  assert abs(g-sum(float(t[k])for k in 'ASMG'))<1e-9
  assert abs(g-float(t['first'])-float(t['later']))<1e-8
  if t['model']=='R0':assert abs(g)<1e-9
 print('40 windows, 647972 frontiers, 24052305 conditional rows, archived weights and 324102 support matches OK')
if __name__=='__main__':tab();tests()
