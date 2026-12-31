from six import *
def metrics():
 sizes=list(map(int,(r0/'logs/example').read_text().split('sizes ')[1].split()))
 assert sizes==[127680,130400,114400,110088,2182]
 orig=read(root/'path5/tables/memory.csv')
 a=[dict(**x,net=int(x['fixed'])+int(x['cal'])+int(x['route']),drift=0,entry=0)for x in orig if x['label']in ('C8','P128')]
 for name,obj in [('Drift16',sizes[1]),('Fold16',sizes[2])]:
  u=next(x for x in a if x['label']=='C8').copy()
  z=wk/'Fold16.bin'if name=='Fold16'else root/'path5/work/H2_8.dat'
  u.update(label=name,object=obj,fixed=z.stat().st_size,fp=sha(z),drift=2724,entry=int(name=='Fold16'),net=z.stat().st_size+419)
  a.append(u)
 export('memory',a)
 weights={z['label']:z['fp']for z in a};weights['A4']=sha(d5/'models/BV_A4.net')
 records=[]
 for label,rows in by(take('ctc'),lambda v:v['label']).items():
  assert len(rows)==44 and len(set(r['decoder']for r in rows))==1
  records.append(dict(experiment='SIR-D6-06-R1',label=label,identifier=rows[0]['identity'],model=weights.get(label,'host'),reader=rows[0]['decoder'],points=len(rows),frames=sum(int(r['checked'])for r in rows),anchor='Current',kind='frozen replay + native decode'if label in ('Drift16','Fold16')else 'prior verified records',scope='LB7 32f / RA C 33f',qp='22 27 32 37',scheme=sha(dist/'frozen.json')))
 export('catalog',records)
 f=[]
 for q in take("closed_select_summary"):
  if q['variant']in ('A','B','C','Next','F','G','K64','K128','K256','Plain'):f.append({k:q[k] for k in ['variant','cfg','gain','change','wins','n','worst','best']})
 export('feedback',f)
 rows=report(take('cost_points'),['base','prev','gain','fold_only','joint','light','initial','later','integer','fold_integer','payload','actual','fold_actual'],[])
 export('fee_summary',rows)
 for u in rows:print(u)
 z=take('ctc_scope')
 total=lambda k:sum(int(i[k])for i in z)
 print(total('triggered'),total('fold_writes'),100*(1-total('fold_writes')/total('triggered')))
 for name in ['Drift16','Fold16']:
  v=[x for x in take('point_differences') if x['variant']==name and x['ref']=='C8']
  for cfg in ['LB','RA']:
   w=[x for x in v if x['cfg']==cfg]
   print(name,cfg,Counter(int(x['saved'])>0 for x in w),min(float(x['pct'])for x in w),max(float(x['pct'])for x in w))
if __name__=='__main__':metrics()
