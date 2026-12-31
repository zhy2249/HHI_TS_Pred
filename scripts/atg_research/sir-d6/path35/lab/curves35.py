from out35 import *
import sys
p=root.parent
sys.path.insert(0,str(p/'e10-q2/ledger'))
import ts_results_ledger as led
sys.path.pop(0)
qps=[22,27,32,37];components=led.BD
ids=['Current','567','A4','Joint27','Radius34','Pool35','End35','Line35']
pairs=[(n,'Current')for n in ids[1:]]+[(n,'567')for n in ids[4:]]+[(n,'Radius34')for n in ids[5:]]+[(n,r) for n in ids[5:] for r in ('Pool35','A4','Joint27') if n!=r]
ids.append('Slim30')
pairs+= [('Line35','End35'),('Slim30','Current')]+[(n,'Slim30')for n in ('Radius34','Pool35','End35','Line35')]
def project(q,ref,rate):
 z=[]
 for qp in qps:
  a=ref[qp];b=q[qp]
  assert all(a[k]==b[k] for k in ['cid','cfg','start','seq','frames','qp','fps','y','u','v','source'])
  x=dict(qp=qp,status='measured',test_record_status='pass',anchor_record_status='pass')
  for tag,row in [('anchor',a),('test',b)]:
   x[tag+'_rate_kbps']=rate(row)
   for c in 'yuv':x[tag+'_psnr_'+c+'_db']=float(row[c])
  z.append(x)
 return z
def table(src,alt=False):
 led.self_test()
 a=by(src,lambda r:(r['cfg'],r['seq']))
 assert len(a)==11 and len(src)==44*len(ids)
 per=[];sel=[];singles=[]
 for (cfg,seq),ls in a.items():
  d={n:{int(x['qp']):x for x in ls if x['label']==n}for n in ids}
  assert len(ls)==4*len(ids) and all(sorted(v)==qps for v in d.values())
  for n in ids:
   for qp in qps:
    r=d[n][qp];b=d['Current'][qp];ref=d['567'][qp]
    assert abs(float(r['rate'])-int(r['bits'])*int(r['fps'])/int(r['frames'])/1000)<1e-9
    assert r['checked']==r['frames']and r['ref_bits']==b['bits']and r['source']==b['stream']
    assert abs(float(b['rate'])-float(b['ref_rate']))<1.e-6
    if n!='Current':
     singles.append(dict(cfg=cfg,seq=seq,qp=qp,label=n,vs_current=100*(int(r['bits'])/int(b['bits'])-1),vs567=100*(int(r['bits'])/int(ref['bits'])-1),ideal_vs_current=100*(float(r['nominal'])-float(b['nominal']))/int(b['bits']),header=int(r['header'])))
  for n,h in pairs:
   z=project(d[n],d[h],lambda r:float(r['rate']))
   v=led.sequence_result(z);assert v['status']=='complete' and not v['imputed_points']and v['max_vba_gap_pp']<1.e-8,(cfg,seq,n,h,v)
   zz=project(d[n],d[h],lambda r:(int(r['bits'])-int(r['header']))*int(r['fps'])/int(r['frames'])/1000.)
   raw=led.sequence_result(zz);assert raw['status']=='complete'
   row=dict(label=n,ref=h,cfg=cfg,seq=seq,**{k:v[k] for k in components},status=v['status'],vba=v['max_vba_gap_pp'],wins=sum(z0['test_rate_kbps']<z0['anchor_rate_kbps']for z0 in z),before_sps=raw['bd_611_pct'])
   per.append(row)
   for qp in qps:
    cost=led.qp_result(z,qp)
    assert cost['status']=='calculated',(cfg,seq,n,h,qp,cost)
    sel.append(dict(label=n,ref=h,cfg=cfg,seq=seq,qp=qp,**{k:cost[k] for k in components},status=cost['status'],vba=cost['max_vba_gap_pp']))
 assert len(per)==11*len(pairs) and len(sel)==44*len(pairs)
 def combine(z,t):
  v=[]
  for key,subset in by(z,lambda q:(q['label'],q['ref'],q['cfg'],q['qp']if t else 0)).items():
   name,ref,cfg,qp=key
   for scope in (('LB7','LBC','LBE')if cfg=='LB'else ('RAC',)):
    c={'BQMall','BasketballDrill','PartyScene','RaceHorsesC'}
    rows=[x for x in subset if scope=='LB7'or (x['seq']in c)==scope.endswith('C')]
    assert len(rows)==dict(LB7=7,LBC=4,LBE=3,RAC=4)[scope]
    b=dict(label=name,ref=ref,cfg=cfg,scope=scope)
    if t:b['qp']=qp
    b.update(clips=len(rows),**{k:mean(x[k]for x in rows) for k in components},wins=sum(x['bd_611_pct']<0 for x in rows),worst=max(x['bd_611_pct']for x in rows))
    if not t:b.update(before_sps=mean(x['before_sps']for x in rows),target3=sum(x['bd_611_pct']<=-3 for x in rows))
    v.append(b)
  return v
 roll=combine(per,False);qp_roll=combine(sel,True)
 for tag,out in [('bd',per),('bd_summary',roll),('qp',sel),('qp_summary',qp_roll),('raw_rate',singles)]:send35(tag,out,not alt)
 return roll
def recalc(save=False):
 rows=read35('ctc')+read35('historical')
 assert len(rows)==396
 return table(rows,not save)
if __name__=='__main__':
 for r in recalc(True):
  if r['scope'] in ('LB7','RAC'):print(r['scope'],r['label'],r['ref'],round(r['bd_611_pct'],6),r['wins'])
