from eleven import *
tab8=tab11;save8=save11
def compute(save=False):
 role={int(x['id']):x['unit'] for x in read(d5/'tables/targets.csv')}
 per=[];fees=[];visits=[];historical=[]
 d4={x['case']:x for x in read(d5/'tables/bv_points.csv')if x['model']=='D'}
 for key,tag,field in [('bvi','i','rowhash'),('ctc','cid','order')]:
  main=tab8('bvi_bits'if key=='bvi'else'ctc');ref={(a[tag],a['label']):a for a in main}
  groups=by(tab8('sites_'+key),lambda v:(v['i'],v['label']))
  assert len(groups)==(88 if key=='ctc'else 70)
  for (i,name),rows in groups.items():
   host=ref[i,'Current'];edge=ref[i,'Scale8'];test=ref[i,name];orig=ref[i,'567']
   den=int(host['bits'])
   x=dict(sample=key,i=i,cfg=test['cfg'],seq=test['seq'],qp=test['qp'],label=name)
   assert [int(r['task'])for r in rows]==list(range(49))
   assert all(r['old']==edge[field]and r['new']==test[field]for r in rows)
   def total(k):return sum(float(r[k])for r in rows)
   assert total('n')==int(test['events'])and total('read')==total('write')
   assert abs(total('gain')-float(edge['nominal'])+float(test['nominal']))<1.e-3
   def diff(k):return (int(edge[k])-int(test[k]))*100/den
   f=dict(**x,gain=100*total('gain')/den,first=100*total('initial')/den,later=100*(total('gain')-total('initial'))/den,payload=diff('payload'),file=diff('bits'),whole=100*(den-int(test['bits']))/den,delta=int(edge['bits'])-int(test['bits']))
   fees.append(f)
   visits.append(dict(**x,**{k:int(total(k))for k in 'n changed paths read write axis mix sat active publishes polar'.split()},peak=rows[0]['peak'],maxback=rows[0]['maxback'],avg=total('read')/total('n')))
   if key=='ctc':
    a=d4[test['case']]
    assert int(a['bits'])==den and abs(float(a['raw'])-float(host['nominal']))<.001 and abs(float(a['old'])-float(orig['nominal']))<.001
    historical.append(dict(**x,**{v:100*(float(host['nominal'])-float(ref[i,v]['nominal']))/den for v in ['567','A4','Scale8',name] if v!=name},candidate=100*(float(host['nominal'])-float(test['nominal']))/den,D4=100*(float(host['nominal'])-float(a['cost']))/den))
   for unit,qs in by(rows,lambda z:role.get(int(z['task']),'EP')).items():
    per.append(dict(**x,unit=unit,**{k:100*sum(float(r[k])for r in qs)/den for k in ('gain','initial')}))
 dims=['sample','label']
 def publish(k,rows):
  if save:save8(k,rows)
  else:assert tab8(k)==[{a:str(b)for a,b in q.items()}for q in rows],k
 publish('fee_points8',fees);publish('traffic',visits)
 cols=['gain','first','later','payload','file','whole']
 out=report(fees,cols,dims)
 for v in out:
  q=[r for r in fees if all(r[k]==v[k]for k in ['cfg','label','sample'])]
  v.update(win=sum(r['delta']>0 for r in q),ties=sum(r['delta']==0 for r in q),worst=min(r['file']for r in q),best=max(r['file']for r in q))
  print(v['sample'],v['label'],v['cfg'],*[round(v[k],6)for k in ('gain','first','later','payload','file','win','ties')])
 publish('fee_total',out)
 publish('fee_clips',report(fees,cols,dims+['seq']));publish('fee_qp',report(fees,cols,dims+['qp']))
 publish('task_gain',report(per,['gain','initial'],dims+['unit']))
 publish('capacity8',report(historical,['567','A4','D4','Scale8','candidate'],['label']))
if __name__=='__main__':compute(True)
