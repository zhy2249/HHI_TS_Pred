from thirteen import *
def run(write=True):
 def emit(k,rows):
  if write:save13(k,rows)
  else:assert tab13(k)==[{a:str(b)for a,b in v.items()}for v in rows],k
 rows=[];traffic=[];caps=[];families=[];decomp=[]
 for sample,field,dig,tag in [('check','i','rowhash','bvi_bits'),('ctc','cid','order','ctc')]:
  src={(x[field],x['label']):x for x in tab13(tag)}
  old={(x[field],x['label']):x for x in tab12(tag)}
  hist={x['case']:x for x in read(d5/'tables/bv_points.csv')if x['model']=='D'}
  for i,chunk in by(tab13('sites_'+sample),lambda r:r['i']).items():
   assert len(chunk)==3
   org=src[i,'Current'];den=int(org['bits']);start=src[i,'Axis8']
   info=dict(sample=sample,cfg=org['cfg'],seq=org['seq'],qp=org['qp'],i=i)
   if sample=='ctc':
    d4=hist[org['case']];assert den==int(d4['bits'])
    a={name:100*(float(org['nominal'])-float(src[i,name]['nominal']))/den for name in ('567','A4','Axis8','PrismS','PrismH')}
    caps.append(dict(cfg=org['cfg'],seq=org['seq'],**a,D4=100*(float(org['nominal'])-float(d4['cost']))/den))
   for x in chunk:
    name=x['label'];res=src[i,name]
    assert res[dig]==x['digest']and res['events']==x['n']and abs(float(res['nominal'])-float(x['cost']))<.0001
    if name=='Axis8':
     assert old[i,'Axis8'][dig]==x['digest'];continue
    k=lambda col:float(x[col])*100/den
    diff=lambda col:(int(start[col])-int(res[col]))*100/den
    gain=(float(start['nominal'])-float(res['nominal']))*100/den
    f=[k('t'+str(j))for j in range(37)];assert abs(sum(f)-gain)<1e-6
    rows.append(dict(**info,label=name,gain=gain,first=k('early'),later=gain-k('early'),first16=k('init'),rest=gain-k('init'),payload=diff('payload'),file=diff('bits'),whole=(den-int(res['bits']))*100/den,delta=int(start['bits'])-int(res['bits'])))
    families.append(dict(**info,label=name,**{'t'+str(j):q for j,q in enumerate(f)}))
    traffic.append(dict(**info,label=name,**{q:int(x[q])for q in ['n','regular','active','changed','cold','first']}))
 fields='gain first later first16 rest payload file whole'.split()
 scores=report(rows,fields,['sample','label'])
 for r in scores:
  a=[t for t in rows if all(r[j]==t[j]for j in ['sample','label','cfg'])]
  r.update(win=sum(x['delta']>0 for x in a),ties=sum(x['delta']==0 for x in a),worst=min(x['file']for x in a),best=max(x['file']for x in a))
  print(r['sample'],r['cfg'],r['label'],*[round(r[q],6)for q in ['gain','file','first','later','first16','rest','win','ties']])
 emit('fee_total',scores);emit('fee_points',rows);emit('traffic',traffic)
 emit('fee_clips',report(rows,fields,['sample','label','seq']));emit('fee_qp',report(rows,fields,['sample','label','qp']))
 emit('capacity',report(caps,['567','A4','Axis8','D4','PrismS','PrismH'],[]))
 f=report(families,['t'+str(i)for i in range(37)],['sample','label'])
 for v in f:
  for i in range(37):
   decomp.append(dict(sample=v['sample'],label=v['label'],cfg=v['cfg'],role=i,nominal=v['t'+str(i)]))
 emit('channel',decomp)
 v=[]
 for (sample,key,cfg),g in by(traffic,lambda z:(z['sample'],z['label'],z['cfg'])).items():
  val=lambda k:sum(x[k]for x in g)
  n=val('n');r=val('regular');t=val('active')
  v.append(dict(sample=sample,label=key,cfg=cfg,n=n,regular=r,touched=t,changed=val('changed'),first=val('first'),cold=val('cold'),coverage=100*t/r,share=100*r/n,move=100*val('changed')/r))
 emit('load',v)
if __name__=='__main__':run()
