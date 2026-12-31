from aggregate import *
prior=p/'N1-N6-inventory/numbered/csv'
def cross():
 old=rows(prior/'versions.csv');n=load('overview');register=[]
 for q in old:
  register.append(dict(id=q['number'],series=q['stage'],role=q['tier'],part=q['use_type'],key=q['id'],model=q['model'],enabled=q['allowed_inputs'],review=q['reference_number'],full=q['full_number'],macro=q['macro'],switch=q['switch'],SPS=q['sps'],LB=q['LB_bd'],RA=q['RA_bd'],LB_CPU=q['LB_time'],RA_CPU=q['RA_time'],model_B=q['bytes'],notes=q['scope_note']))
 for r in n:
  q=next(d for d in load('catalog')if d['id']==r['id'])
  register.append(dict(id=q['id'],series='NL1',role=q['role'],part=q['part']+'·'+r['kind'],key=q['run'],model=q['model'],enabled=q['scope'],review=q['ref'],full=q['full'],macro='JVET_BJUT_ATG_NL1',switch=q['mode'],SPS=q['SPS'],LB=r['LB_bd'],RA=r['RA_bd'],LB_CPU=r['LB_time'],RA_CPU=r['RA_time'],model_B=r['bytes'],notes='原生前缀＋16点整数重放。时间空白表示未做整窗计时。'))
 assert len(register)==len({r['id']for r in register})==615
 register.sort(key=lambda v:(v['id'][:2],'全单合减对'.index(v['id'][3]),v['id']))
 write(tables/'register.csv',register)
 xx=[]
 oldtag=uniq(rows(E/'tables/points.csv'),'method','case')
 pr_pts=rows(prior/'points.csv')
 for t in range(1,7):
  name=f'N{t}-全01';r=next(q for q in register if q['id']==name)
  for c in cfgs:
   if t in (1,4):
    allv=uniq([q for q in pr_pts if q['id_number']==name],'case')
    assert len(allv)==16
    g=next(q for q in rows(E/'tables/overview.csv') if q['method']==parent(t))
    direct=[];wins=0
    for title in ['BQMall','Johnny']:
     curve=[]
     for k,q in cat.items():
      if q['sequence']!=title or q['config']!=c:continue
      new=allv[k,];pr=oldtag[parent(t),k]
      assert int(pr['ref_bits'])==int(new['ref'])and q['source']==pr['source']
      for col in ['qp','start','frames']:assert pr[col]==new[col]==q[col]
      pt=dict(qp=int(q['qp']),status='measured',test_record_status='pass',anchor_record_status='pass',test_rate_kbps=float(new['kbps']),anchor_rate_kbps=float(pr['rate']))
      for ch in 'yuv':
       assert float(pr[ch])==float(new[ch])==float(q[ch])
       pt['test_psnr_'+ch+'_db']=pt['anchor_psnr_'+ch+'_db']=float(q[ch])
      curve.append(pt);wins+=int(new['bit'])<int(pr['bits'])
     res=led.sequence_result(curve);assert res['status']=='complete' and not res['imputed_points'];direct.append(res[metrics[-1]])
    first=stats.mean(direct);oldrate=float(g[c])
   else:
    g=next(x for x in load('acceptance')if x['id']==name and x['cfg']==c);oldrate=float(g['old_bd']);first=float(g['direct']);wins=g['wins']
   xx.append(dict(task='N'+str(t),id=name,series=r['series'],cfg=c,model=r['model'],bd=r[c],g3=oldrate,vs_g3=first,wins=wins,status='通过'if first<=0 and float(r[c])<=oldrate else'未达',note='存量复核'if t in (1,4)else '本轮实测'))
 write(tables/'all_six.csv',xx)
 print([(x['task'],x['cfg'],round(x['vs_g3'],4),x['status'])for x in xx])
if __name__=='__main__':cross()

