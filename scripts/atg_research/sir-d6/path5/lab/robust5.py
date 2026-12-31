from five import *
def robust():
 table=[]
 for basedata,desc in [('bd','CTC'),('ab_points','BVI')]:
  d=take(basedata)
  for c in ['LB','RA']:
   if desc=='CTC':
    options={b:[(z['seq'],float(z['bd_611_pct']))for z in d if z['label']=='C8' and z['ref']==b and z['cfg']==c]for b in ('Current','567','P128','A4')}
   else:
    options={v:[(q,mean(float(z[v])for z in l))for q,l in by([t for t in d if t['cfg']==c],lambda t:t['seq']).items()]for v in ['Both','joint']}
   for k,a in options.items():
    loo=[mean(v for j,v in a if j!=x)for x,_ in a];v=mean(x[1]for x in a)
    table.append(dict(set=desc,cfg=c,ref=k,n=len(a),mean=v,low=min(loo),high=max(loo),pos=sum(t[1]>0 for t in a),neg=sum(t[1]<0 for t in a),zero=sum(t[1]==0 for t in a)))
 export('stability',table)
def role():
 x=take('ab_bits');assert len(x)==175
 y={(v['i'],v['label']):v for v in take('bvi_bits')}
 z={(v['i'],v['mode']):v for v in take('branch_check_points')if v['width']=='8'}
 modes={'Neither':'3_3','Readout':'3_1','Structure':'3_2','Both':'3_0'}
 points={v['i']:v for v in take('ab_points')};assert len(points)==35
 for i,ls in by(x,lambda r:r['i']).items():
  d={v['label']:v for v in ls};assert d['Both']['digest']==y[i,'C8']['digest'] and d['Current']['digest']==co[i]['source']
  g=points[i];den=int(co[i]['bits'])
  for k,m in modes.items():
   assert d[k]['rowhash']==z[i,m]['digest']
   num=100*(int(y[i,'P128']['bits'])-int(d[k]['bits']))/den
   assert abs(num-float(g[k]))<1.e-9
  val=100*(int(d['Structure']['bits'])+int(d['Readout']['bits'])-int(d['Both']['bits'])-int(d['Neither']['bits']))/den
  assert abs(val-float(g['joint']))<1e-9
 for v,u in zip(report(list(points.values()),list(modes)+['joint','read_extra','struct_extra'],[]),take('ab_roll'),strict=True):
  assert v['cfg']==u['cfg']and all(abs(v[k]-float(u[k]))<1e-9 for k in list(modes)+['joint','read_extra','struct_extra'])
 print('175 frozen-weight factorial charges checked')
if __name__=='__main__':robust();role()
