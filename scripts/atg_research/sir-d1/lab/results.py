from means import *
def go():
 base=idx(get('parts'),'case','version','task')
 joint=idx(get('joint'),'case','method','reader')
 models=idx(get('pair_points'),'case','variant')
 rp=idx(get('rom'),'case','model')
 p=idx(get('replacement_points'),'case','method')
 control=idx(get('adapt'),'case','mode','rule')
 ac=idx(get('packed_check'),'model','scope','cfg')
 labels=['filter','joint','sig','last','pred','lfnst']
 x=[];sc=[];sep=[];qp=[];grad=[]
 for k,s in cases.items():
  row=dict(case=k,cfg=s['cfg'],seq=s['seq'],start=s['start'],qp=s['qp'],window=s['window'],frames=s['frames'],current_bits=exp(k))
  for v in ['508','567']:
   y=models[k,'pairFilter'];row['gain'+v]=float(y['gain'+v])
   z=[base[k,v,str(j)]for j in range(37)]
   row['baseline'+v]=sum(float(r['parent_vs_raw'])for r in z)*100/exp(k)
   row['total'+v]=row['baseline'+v]+row['gain'+v]
   for i,n in enumerate(labels):
    row[v+'_'+n]=float(joint[k,'D4y'if i==0 else'D4',str(i)]['save'+v])*100/exp(k)
   assert abs(sum(row[v+'_'+n]for n in labels)-row['gain'+v])<1.e-9
  row['d4']=float(p[k,'D4']['gain567'])
  row['adv_lo']=float(control[k,'all','prior']['lo'])*100/exp(k)
  row['adv_hi']=float(control[k,'all','prior']['hi'])*100/exp(k)
  row['reads']=int(rp[k,'pairFilter']['probes']);row['regular']=int(y['regular'])
  x.append(row)
 keys=list(x[0])[8:-2]
 for (w,c),ks in scopes().items():
  a=[i for i in x if i['case']in ks]
  groups=by(a,lambda r:r['seq'])
  def ag(qs):
   return {j:mean(mean(z[j]for z in y)for y in by(qs,lambda r:r['seq']).values())for j in keys}
  q=dict(**head(w,c,ks),**ag(a),better=sum(r['gain567']>0 for r in a),extra_pos=sum(r['gain567']>r['567_sig']for r in a))
  val=[ag(v)['gain567']for v in groups.values()];q['seqs_better']=sum(y>0 for y in val)
  q['without_sig']=q['gain567']-q['567_sig']
  q['sig_share']=100*q['567_sig']/q['gain567']
  assert abs(q['gain567']-float(ac['pairFilter',w,c]['gain567']))<1.e-8
  sc.append(q)
  for name,y in groups.items():
   sep.append(dict(scope=w,cfg=c,seq=name,points=len(y),**ag(y),better=sum(r['gain567']>0 for r in y)))
  for j,y in sorted(by(a,lambda r:r['qp']).items()):
   qp.append(dict(scope=w,cfg=c,qp=j,points=len(y),**ag(y)))
 save('main',sc);save('individual',x);save('perseq',sep);save('perqp',qp)
 for r in sc:
  print(r['scope'],r['cfg'],*(round(r[j],5)for j in ('gain567','567_sig','without_sig','sig_share','adv_lo','adv_hi')),r['better'],r['points'])
if __name__=='__main__':go()
