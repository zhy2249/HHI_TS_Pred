from validate import *
def select(name,grp,**kwargs):
 return [v for v in read(out/(name+'.csv')) if int(v['i']) in groups[grp] and all(v[k]==str(val)for k,val in kwargs.items())]
def avg(r,k):return np.mean([float(v[k])for v in r])
def total(r,k):return sum(float(v[k])for v in r)
def report():
 X=[];Y=[];W=[];Z=[]
 for name,ii in groups.items():
  for tag in ['X1','X2','X3']:
   p=[r for r in select('path',name)if r['name']==tag]
   X.append(dict(scope=name,scheme=tag,**{k:avg(p,k)for k in ['diff','R','D','integer','post','raw','Q12','Q12post']},words=int(total(p,'wordSwitch')),active=int(total(p,'active')),maxout=max(float(t['maxamp'])for t in p)))
   for fee in ('occ','post','mixed','source','smooth','flat','low','high'):
    z=select('stress',name,method=tag,fee=fee);Y.append(dict(scope=name,scheme=tag,price=fee,**{k:avg(z,k) for k in ['gain','plus','loss','charge0.01','charge0.025','charge0.05','charge0.1','charge0.25']}))
   for cap in [0,.125,.25,.5,1.,2.,4.,8.,1e80]:
    y=select('gate',name,method=tag,cap=cap)
    work=total(y,'repeat')/total(y,'allcols')
    W.append(dict(scope=name,scheme=tag,cap=cap,tu=int(total(y,'total')),opened=int(total(y,'trigger')),prefix=int(total(y,'allcols')),repeat=int(total(y,'repeat')),work=work,improvement=avg(y,'gain'),lost=avg(y,'miss'),breakEven=2/work))
  for m in ['fixed','occupied']:
   z=select('collective',name,mode=m,tag=9);a=select('four',name,mode=m);b=select('flags',name,mode=m)
   q=select('syndrome',name,mode=m,objective='F')
   aa=[t for t in select('atomtest',name,mode=m,sub=2)if t['name']=='joint']
   by=[t for t in select('atomtest',name,mode=m,sub=2)if t['name']=='F']
   Z.append(dict(scope=name,mode=m,eligible=int(total(z,'tu')),allstate=int(total(a,'allstate')),short=avg(a,'cheap0')/100,long=avg(z,'within'),flip=avg(z,'flip'),oracle16=avg(z,'oracle'),double4=avg(a,'arbitrary'),one4=avg(b,'oracle'),charged=avg(b,'bitBoth'),syndrome=avg(q,'gain'),freedom=avg(q,'F'),pairGain=avg(aa,'g'),pairF=avg(aa,'freedom'),rawGain=avg(by,'g'),rawF=avg(by,'freedom')))
 for x,y in [('pathmeans',X),('risk',Y),('budget',W),('pooled',Z)]:save(x,y)
if __name__=='__main__':report()
