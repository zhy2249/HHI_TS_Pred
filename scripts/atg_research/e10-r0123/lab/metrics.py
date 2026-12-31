from design import *
sys.path.insert(0,str(root/'ledger'));import ts_results_ledger as led
seqs=['BQMall','Johnny'];qps=[22,27,32,37]
def prior():
 tab=rows(d/'results/atg_e10_mixed/n1/bvi_points.csv')+rows(d/'results/atg_e10_mixed/nx/points.csv')
 ar=[]
 for p0 in tab:
  t=int(p0.get('group','1'))
  if int(p0['mask'])!=(15 if t in (2,3)else 31):continue
  key=p0['case']
  assert p0['reference']==cat[key]['source']
  assert all(abs(float(p0[q])-float(cat[key][q]))<1e-7 for q in 'yuv')
  a=dict(case=key,stage='PRE',group=0,task=t,method='pre_N'+str(t),cfg=p0['cfg'],title=p0['seq'],start=p0['start'],frames=p0['frames'],qp=p0['qp'],code=p0['code'],bits=p0['bits'],ref_bits=p0['ref_bits'],header_bits=p0['signal_bits'],rate=p0['rate_kbps'],ref_rate=p0['anchor_kbps'],delta_pct=p0['delta_pct'],y=p0['y'],u=p0['u'],v=p0['v'],digest=p0['stream'],source=p0['reference'])
  ar.append(a)
 assert len(ar)==96
 return ar
def digest(points,pre=''):
 led.self_test()
 points=points+prior();write(tables/(pre+"points.csv"),points)
 lookup=idx(points,'method','cfg','title','qp')
 for k in cat:
  q=cat[k];v=next(a for a in points if a['case']==k)
  lookup['Current',v['cfg'],v['title'],v['qp']]=dict(v,bits=v['ref_bits'],rate=v['ref_rate'],header_bits='0')
 totals=[];curves=[];qpdata=[];means=[];done=set()
 def comp(c,i,j='Current',what='direct'):
  if (c,i,j)in done:return
  done.add((c,i,j))
  desc=dict(cfg=c,candidate=i,reference=j,contrast=what)
  xx=[];dd=[];nn=[]
  for title in seqs:
   changes=[];curve=[];raw=[]
   for q in qps:
    z=dict(qp=q,status='measured',test_record_status='pass',anchor_record_status='pass')
    w=dict(z);a,b=[lookup[h,c,title,str(q)]for h in (i,j)]
    assert a['case']==b['case']and a['source']==b['source']
    for tag0,t in [('test',a),('anchor',b)]:
     v=float(t['rate'])
     z[tag0+'_rate_kbps']=v
     w[tag0+'_rate_kbps']=v*(1-int(t['header_bits'])/int(t['bits']))
     for ch in 'yuv':z[tag0+'_psnr_'+ch+'_db']=w[tag0+'_psnr_'+ch+'_db']=float(t[ch])
    curve.append(z);raw.append(w);changes.append(100*(int(a['bits'])/int(b['bits'])-1))
   q0=led.sequence_result(curve);q1=led.sequence_result(raw)
   assert q0['status']==q1['status']=='complete' and not q0['imputed_points']
   x=dict(**desc,title=title,**q0,header_free=q1['bd_611_pct'],wins=sum(y<0 for y in changes))
   curves.append(x);xx.append(x);dd+=changes
   for q,diff in zip(qps,changes):
    v=led.qp_result(curve,q);assert not v['calculation_error']
    t=dict(**desc,title=title,delta_pct=diff,**v);qpdata.append(t);nn.append(t)
  fields=[*led.BD,'header_free']
  for q in qps:
   v=[a for a in nn if a['qp']==q];assert len(v)==2
   means.append(dict(**desc,qp=q,**{j:stats.mean(r[j]for r in v)for j in [*led.BD,'delta_pct']}))
  r=dict(**desc,**{j:stats.mean(a[j]for a in xx)for j in fields},BQMall=xx[0]['bd_611_pct'],Johnny=xx[1]['bd_611_pct'],wins=sum(t<0 for t in dd),worst=max(dd))
  totals.append(r);return r['bd_611_pct']
 for c in cfgs:
  for h in dict.fromkeys(r['method']for r in points):comp(c,h)
  for g in gs:
   for t in range(8):
    a,h,b=(name(z,g,t)for z in ['R0','H','R1'])
    comp(c,h,a,'cold_vs_old');comp(c,b,h,'switch_sample');comp(c,b,a,'combined_change')
    if t not in (0,7):
     for reference,z in [(a,'old_to_pre'),(h,'legacy_to_pre'),(b,'fixed_bvi_to_pre')]:
      comp(c,'pre_N'+str(t),reference,z)
    if t not in (0,7) and any(w['stage']=='R2'for w in points):
     for z,j in [('R2',2),('R3',3),('NT',4)]:
      comp(c,name(z,j,t),a,'vs_r0');comp(c,name(z,j,t),b,'vs_r1')
   if any(w['stage']=='R2'for w in points):
    for z,j in [('R2',2),('R3',3),('NT',4)]:
     for v in ['R0','R1']:comp(c,name(z,j,7),name(v,g,7),'same_coverage')
     comp(c,name(z,j,7),name('R0',g,0),'legacy_full')
     comp(c,name(z,j,7),name('R1',g,0),'retrained_full')
    for z in ('R0','R1','H'):
     comp(c,name(z,g,0),name(z,g,7),'outside_six')
  if any(w['stage']=='R2'for w in points):
   for t in range(1,8):
    if t<=6:
     for z,j in [('R2',2),('R3',3),('NT',4)]:comp(c,name(z,j,t),'pre_N'+str(t),'vs_pre')
    comp(c,name('R2',2,t),name('NT',4,t),'temporal')
    comp(c,name('R3',3,t),name('R2',2,t),'simplify')
    comp(c,name('R3',3,t),name('NT',4,t),'compact_vs_nt')
 for k,q in [('summary',totals),('curves',curves),('qp',qpdata),('qp_mean',means)]:write(tables/(pre+k+'.csv'),q)
 tab=idx(totals,'cfg','candidate','reference')
 for c in cfgs:
  for t in [7,0,1,6,4,2,5,3]:
   print(c,t,*['/'.join(f"{tab[c,name(z,g,t),'Current']['bd_611_pct']:.4f}"for z in ('R0','H','R1'))for g in gs],*([round(tab[c,name(z,j,t),'Current']['bd_611_pct'],4)for z,j in [('R2',2),('R3',3),('NT',4)]]if not pre and t else[]))
if __name__=='__main__':
 if (tables/'open_points.csv').exists():digest(read('r1_points')+read('open_points'))
 else:digest(read('r1_points'),'base_')
