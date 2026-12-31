from bench import *
def groupMeans(z,keys,vals):
 for tag,ii in split().items():
  g={}
  for q in z:
   if int(q['i'])not in ii:continue
   k=tuple(q[s]for s in keys);g.setdefault(k,[]).append(q)
  for k,t in g.items():
   assert len(t)==len(ii),(tag,k,len(t))
   yield dict(setname=tag,**dict(zip(keys,k)),points=len(t),**{x:float(np.mean([float(a[x])for a in t]))for x in vals})
def rows(name):return read(out/(name+'.csv'))
def agg(name,target,cols,values):
 v=list(groupMeans(rows(name),cols.split(),values.split()));write(target,v);return v
def main():
 z=agg('old','qsum','rule','gain D R first later trials available move drop add pure variableK sameL Kplus Kminus both')
 agg('rank','front','scope filter slots cap','calls oracle_repricing rawPick omniscient')
 agg('bound','allowance','group part detail scope','unmarked best tax')
 agg('menu','markers','family part','base free noFlag flagLoss gain used')
 agg('ring','ringmean','alpha direction','gain raw R first pos neg support K eligible')
 agg('tax','pricefee','pool scope fee','net gross')
 agg('suffix','suffixmean','k scope gate','eligible freeMarker net')
 s=rows('sweep');o=rows('old');b=rows('anchor')
 write('mainPoints',[v for v in s if v['price']=='old'and not float(v['toll'])and v['lock']=='0'and v['tag']in ('R','J','N')])
 write('priced',[v for v in o if v['rule'] in ('3_all','3_terminal','3_CG','3_CGfixedL','3_CGK','3_CGmove','5_CG')])
 def total(a,k):return int(sum(float(y[k])for y in a))
 def avg(a,k):return float(np.mean([float(y[k])for y in a]))
 y=[]
 for name,ii in split().items():
  for who in ['R','J','N']:
   chosen=lambda w:[d for d in s if int(d['i'])in ii and d['price']=='old'and d['tag']==who and d['lock']=='0'and int(d['width'])==w and not float(d['toll'])]
   t=chosen(4)
   a=[d for d in rows('margin')if int(d['i'])in ii and d['bound']=='own'and d['tag']==('N'if who=='J'else who)]
   paid=np.mean([(2400. if row(i)['cfg']=='LB'else 4800.)/bits(i)for i in ii])
   m=total(a,'tiles')
   y.append(dict(split=name,tag=who,points=len(ii),tu=total(t,'n'),quads=m,changed=total(t,'changedPackets'),Kchange=total(t,'KPackets'),cg=total(t,'cgFlip'),insert=total(t,'insert'),erased=total(t,'erase'),amp=total(t,'nonzeroAdj'),counts4=total(t,'op'),counts16=total(chosen(16),'op'),nominal=avg(t,'gain'),netVersion=avg(t,'gain')-paid,paid=paid,positive=sum(float(x['gain'])>1e-9 for x in t),w16=avg(chosen(16),'gain'),whole=avg(chosen(1024),'gain')))
 write('scale',y)
 cost=[];q=read(data/'costs.csv')
 for i in range(4):
  b1=next(x for x in s if x['i']==str(i)and x['tag']=='R' and x['width']=='4'and x['price']=='old'and x['lock']=='0'and not float(x['toll']))
  b2=next(x for x in s if x['i']==str(i)and x['tag']=='R' and x['width']=='16'and x['price']=='old'and x['lock']=='0'and not float(x['toll']))
  x,o0,l,w,d,p,I,ty,n=inp(i)
  us=float(q[i]['dec'])*20000;ns=float(q[i]['enc'])*2e7
  cost.append(dict(i=i,case=row(i)['case'],slots=len(x),active=np.count_nonzero(o0),packets=sum(l//4+1),perPair4=int(b1['op']),perPair16=int(b2['op']),decPerTU_us=us/len(l),decPerNZ_ns=us*1000/np.count_nonzero(o0),encPerTest4_ns=ns/int(b1['op']),encPerTest16_ns=ns/int(b2['op'])))
 write('work',cost)
 for r in y:
  if r['split']in ('Q6','Q2','L26','LB8'):print(r['split'],r['tag'],[r[k]for k in ['quads','Kchange','cg','counts4','counts16']],np.round([r[k]for k in ['nominal','netVersion','w16','whole']],6))
 for k in ['3_all','3_terminal','3_CG','3_CGmove','3_CGfixedL','3_CGamp','3_CGK','3_m','5_terminal','5_CG']:
  v=[t for t in z if t['rule']==k]
  if v:print(k,[(a["setname"],round(a['gain'],6))for a in v])
if __name__=='__main__':main()
