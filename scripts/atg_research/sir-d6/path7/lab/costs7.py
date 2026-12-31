from seven import *
def perform(write=False):
 units={int(v['id']):v['unit']for v in read(d5/'tables/targets.csv')}
 per=[];cross=[];flow=[]
 for key in ('bvi','ctc'):
  tag='i' if key=='bvi'else 'cid'
  source=tab7('bvi_bits' if key=='bvi'else 'ctc')
  records={(u[tag],u['label']):u for u in source}
  meter='rowhash' if key=='bvi'else 'order'
  for i,r in by(tab7('cost_'+key),lambda x:x['id']).items():
   host=records[i,'Current'];e=records[i,'Edge4'];f=records[i,'Fold16']
   den=int(host['bits']);x=dict(sample=key,i=i,cfg=e['cfg'],seq=e['seq'],qp=e['qp'])
   assert [int(v['task'])for v in r]==list(range(49))
   assert all(t['edgehash']==e[meter]and t['foldhash']==f[meter]for t in r)
   assert sum(int(v['n'])for v in r)==int(e['events'])
   total=lambda k:sum(float(v[k])for v in r)
   assert abs(total('saved')-(float(f['nominal'])-float(e['nominal'])))<.0001
   assert abs(total('initial')+total('follow')-total('saved'))<1.e-8
   for u,t in by(r,lambda s:units.get(int(s['task']),'EP')).items():
    per.append(dict(**x,unit=u,**{k:100*sum(float(q[k])for q in t)/den for k in ['saved','initial','follow']}))
   cross.append(dict(**x,nominal=total('saved')*100/den,initial=total('initial')*100/den,later=total('follow')*100/den,payload=100*(int(f['payload'])-int(e['payload']))/den,actual=100*(int(f['bits'])-int(e['bits']))/den,total=100*(den-int(e['bits']))/den))
   flow.append(dict(**x,events=e['events'],**{k:int(total(k))for k in ('changed','extra','read','reached')},**{k:r[0][k]for k in 'nodes published terms slots hit max_n max_g width object'.split()}))
 agg=report(cross,['nominal','initial','later','payload','actual','total'],['sample'])
 effects=report(per,['saved','initial','follow'],['sample','unit'])
 slices=report(cross,['nominal','actual','total'],['sample','seq'])
 runs=report(cross,['nominal','actual','total'],['sample','qp'])
 for k,r in [('traffic',flow),('transfer',effects),('value',agg),('value_points',cross),('value_clips',slices),('value_qp',runs)]:
  if write:save7(k,r)
  else:assert [{k:str(z)for k,z in v.items()}for v in r]==tab7(k),k
 for q in agg:
  print(q['sample'],q['cfg'],*[round(q[k],6)for k in ['nominal','initial','later','payload','actual']])
 for t,v in by(flow,lambda x:x['sample']).items():
  print(t,[(k,sum(int(u[k])for u in v))for k in ['events','read','changed','extra','nodes','published','terms','slots','hit']])
if __name__=='__main__':perform(True)
