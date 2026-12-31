from fifteen import *
def run(write=True):
 def emit(k,rows):
  if write:save15(k,rows)
  else:assert tab15(k)==[{a:str(b)for a,b in v.items()}for v in rows],k
 rows=[];traffic=[];caps=[];families=[]
 for part,field,dig,src in [('check','i','rowhash','bvi_bits'),('ctc','cid','order','ctc')]:
  data={(v[field],v['label']):v for v in tab15(src)}
  old={(v[field],v['label']):v for v in tab13(src)}
  hist={x['case']:x for x in read(d5/'tables/bv_points.csv')if x['model']=='D'}
  signs={x['i']:x for x in tab12('sites_'+part) if x['label']=='Axis8'}
  for i,z in by(tab15('verified_'+part),lambda v:v['i']).items():
   a=data[i,'Current'];den=int(a['bits']);ref=data[i,'PrismS'];assert old[i,'PrismS'][dig]==ref[dig]
   info=dict(sample=part,cfg=a['cfg'],seq=a['seq'],qp=a['qp'],i=i);scale=100/den
   if part=='ctc':
    q=hist[a['case']];assert int(q['bits'])==den
    caps.append(dict(cfg=a['cfg'],seq=a['seq'],**{k:(float(a['nominal'])-float(data[i,k]['nominal']))*scale for k in ['567','A4','PrismS','PrismH','Arc384','Arc512']},D4=(float(a['nominal'])-float(q['cost']))*scale))
   v0={v['label']:v for v in z}
   assert len(z)==2
   for name,x in v0.items():
    v=data[i,name]
    assert x['n']==v['events']and x['digest']==v[dig]and abs(float(x['cost'])-float(v['nominal']))<.0001
    assert all(signs[i][k]==x[k]for k in ('n','paths','published','frames','active'))
    diff=lambda k:(int(ref[k])-int(v[k]))*scale
    gain=(float(ref['nominal'])-float(x['cost']))*scale
    rows.append(dict(**info,label=name,gain=gain,payload=diff('payload'),file=diff('bits'),whole=100-scale*int(v['bits']),delta=int(ref['bits'])-int(v['bits'])))
    traffic.append(dict(**info,label=name,**{k:int(x[k])for k in ['n','active','paths','published']}))
   b,h=v0['Arc384'],v0['Arc512']
   r={k:(float(b[k])-float(h[k]))*scale for k in ['first','ep','cost']+['t'+str(j)for j in range(49)]}
   assert abs(sum(r['t'+str(j)]for j in range(49))-r['cost'])<1e-6
   families.append(dict(**info,**r,reg=r['cost']-r['ep'],later=r['cost']-r['first']))
 fields='gain payload file whole'.split()
 scores=report(rows,fields,['sample','label'])
 for r in scores:
  a=[t for t in rows if all(r[j]==t[j]for j in ['sample','label','cfg'])]
  r.update(win=sum(x['delta']>0 for x in a),ties=sum(x['delta']==0 for x in a),worst=min(x['file']for x in a),best=max(x['file']for x in a))
  print(r['sample'],r['cfg'],r['label'],*[round(r[q],6)for q in ['gain','file','win','ties']])
 emit('fee_total',scores);emit('fee_points',rows);emit('traffic',traffic)
 emit('fee_clips',report(rows,fields,['sample','label','seq']));emit('fee_qp',report(rows,fields,['sample','label','qp']))
 emit('capacity',report(caps,['567','A4','PrismS','PrismH','D4','Arc384','Arc512'],[]))
 emit('composition',report(families,['first','ep','cost','reg','later']+['t'+str(j)for j in range(49)],['sample']))
 v=[]
 for (sample,key,cfg),g in by(traffic,lambda z:(z['sample'],z['label'],z['cfg'])).items():
  val=lambda k:sum(x[k]for x in g)
  n=val('n');r=val('active');t=val('paths')
  v.append(dict(sample=sample,label=key,cfg=cfg,n=n,active=r,paths=t,publish=val('published'),share=100*r/n,terminal=100*t/r,lookups=2*r+10*t,inputs_per_bin=(2*r+10*t)/n,weight_bytes=((8 if key=='Arc384'else 16)*(2*r+10*t)+(24 if key=='Arc384'else 32)*r+16*t)/n))
 emit('load',v)
if __name__=='__main__':run()
