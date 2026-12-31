from data import *
def summarize():
 rec=load('local_clock');assert len(rec)==72
 z=[]
 for i,q in by(rec,lambda r:r['i']).items():
  a=by(q,lambda r:r['label']);assert len(a)==3
  x=q[0];v={k:x[k]for k in ('i','seq','cfg','qp','n')}
  for k,rs in a.items():
   assert len(rs)==3 and len(set(r['hash']for r in rs))==1 and sorted(int(r['position'])for r in rs)==[0,1,2]
   v[k]=median(float(r['unit'])for r in rs)
   v[k+'_min']=min(float(r['unit'])for r in rs);v[k+'_max']=max(float(r['unit'])for r in rs)
   if k!='A4':assert next(r for r in load('packed_'+k)if r['i']==i)['rows']==rs[0]['hash']
  z.append(v)
 save('timings',z)
 for key in ['A4','four','shift']:
  print(key,*[round(q,4)for q in [mean(r[key]for r in z),min(r[key]for r in z),max(r[key]for r in z),mean(100*r[key]/r['A4']for r in z)]])
def legacy():
 md={r['i']:r for r in load('cohort') if r['part']=='check'}
 scores=[dict(i=r['id'],task=r['task'],base=100*(float(r['current'])-float(r['original']))/int(md[r['id']]['bits']),A4=100*(float(r['original'])-float(r['c0']))/int(md[r['id']]['bits']),D4=100*(float(r['original'])-float(r['c4']))/int(md[r['id']]['bits']))for r in read(d5/'tables/bv_full.csv')]
 save('legacy',scores)
 tags=read(d5/'tables/targets.csv')+[dict(key='EP',label='旁路')]
 out=[]
 tab=load('quant_summary_check')
 for cfg in ['LB','RA']:
  scope=[r for r in scores if md[r['i']]['cfg']==cfg]
  for task,rows in by(scope,lambda r:r['task']).items():
   values={key:mean(mean(q[key]for q in v) for v in by(rows,lambda r:md[r['i']]['seq']).values())for key in ['base','A4','D4']}
   values.update({k:float(next(r for r in tab if r['label']==k and r['cfg']==cfg)['r'+task])for k in ('four','shift')})
   role=tags[int(task)]
   out.append(dict(cfg=cfg,id=task,key=role['key'],title=role['label'],**values,delta=values['shift']-values['A4']))
 save('destinations',out)
if __name__=='__main__':legacy();summarize()
