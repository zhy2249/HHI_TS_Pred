from data import *
base_fields='main static4 static3 fix terms own other memory'.split()
def run(part):
 data=load('contribution_'+part)
 meta={r['i']:r for r in load('cohort')if r['part']==part}
 legacy={r['i']:r for r in read(d5/'tables/bv_development.csv')}
 rates={(r['i'],r['label']):r for r in load('quant_points_'+part)}
 assert len(data)==len(meta)*38
 rows=[]
 for id0,z in by(data,lambda x:x['i']).items():
  r=meta[id0]
  assert sum(int(x['n'])for x in z)==int(r['regular'])+int(r['ep'])
  factor=100/int(r['bits']);details={k:sum(float(x[k])for x in z)*factor for k in base_fields}
  baseline=sum(float(x['raw'])-float(x['old'])for x in z)*factor
  p=dict(i=id0,cfg=r['cfg'],seq=r['seq'],qp=r['qp'],frames=r['frames'],bits=r['bits'],baseline=baseline,**details)
  p.update(cross=p['main']-p['own'],within=p['main']-p['other'],interaction=p['main']-p['other']-p['own']+p['terms'],adaptive=p['main']-p['fix'],history=p['main']-p['static4'])
  for label in ('four','shift'):
   q=rates[id0,label];p[label]=float(q['gain'])
   assert abs(float(q['origin'])-p['main'])<1e-7 and abs(float(q['baseline'])-baseline)<1e-7
  if part=='check':
   t=legacy[id0];assert r['cfg']==t['cfg']and r['seq']==t['seq']and r['qp']==t['qp'] and abs(float(t['base'])-baseline)<1e-7
   p.update(A4=float(t['A']),D4=float(t['D']))
  p['error']=max(float(x['peak'])for x in z);p['different']=sum(int(x['differ'])for x in z);rows.append(p)
 save('transfer_points_'+part,rows);tab=[]
 for cfg,g in by(rows,lambda x:x['cfg']).items():
  groups=by(g,lambda x:x['seq'])
  stamp={k:mean(mean(t[k]for t in v)for v in groups.values())for k in list(rows[0])[6:-2]}
  tab.append(dict(cfg=cfg,titles=len(groups),n=len(g),wins=sum(x['cross']>0 for x in g),positive=sum(mean(t['cross']for t in v)>0 for v in groups.values()),**stamp,error=max(x['error']for x in g),different=sum(x['different']for x in g)))
  print(part,cfg,'positive',tab[-1]['wins'],len(g), ' '.join(f'{k}={v:.5f}'for k,v in stamp.items()))
 save('transfer_'+part,tab)
if __name__=='__main__':run(sys.argv[1])
