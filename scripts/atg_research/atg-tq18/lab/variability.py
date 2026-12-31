from analysis import *
def profile(strict=False):
 pts=readtab('points');tt=readtab('curves')
 idx={(p['mode'],p['cfg'],p['seq'],p['qp']):p for p in pts}
 pocs=defaultdict(dict)
 for f in readtab('frames'):pocs[f['mode'],f['cfg'],f['seq'],f['qp0']][f['poc']]=f
 summary=[];rows=[]
 for row in tt:
  c,t,m,b=(row[x]for x in ['cfg','seq','mode','ref'])
  n=idx[m,c,t,22]['n']
  full=set(range(n))
  sections={'all':full}
  if c=='AI':
   sections.update({f'poc_{i}':{i}for i in full});sections.update({f'drop_{i}':full-{i}for i in full})
  else:
   sections['poc_1_15']=set(range(1,16)); sections['poc_16_31']=set(range(16,32))
   if c=='RA':sections['poc_32']={32}
  for label,section in sections.items():
   tr=[]
   for q in Q:
    d=dict(qp=q,status='measured',anchor_record_status='pass',test_record_status='pass')
    detail=dict(cfg=c,seq=t,mode=m,ref=b,scope=label,frames=len(section),qp=q)
    for v,h in [(b,'anchor'),(m,'test')]:
     r=idx[v,c,t,q]
     fr=[pocs[v,c,t,q][j]for j in sorted(section)]
     assert len(fr)==len(section)
     ev=measure(dict(kbps=r['kbps']*sum(o['bits']for o in fr)/r['bits']*n/len(fr),**{k:stat.mean(o[k]for o in fr) for k in 'yuv'}))
     d.update({h+'_'+k:val for k,val in ev.items()})
    tr.append(d)
    rows.append(dict(**detail,rate_pct=100*(d['test_rate_kbps']/d['anchor_rate_kbps']-1),**{'d'+k:d['test_psnr_'+k+'_db']-d['anchor_psnr_'+k+'_db']for k in 'yuv'}))
   res=led.sequence_result(tr)
   if label=='all':assert all(abs(row[k]-res[k])<1e-7 for k in led.BD)
   res={k:res[k]for k in [*led.BD,'status','calculation_error']}
   summary.append(dict(cfg=c,seq=t,mode=m,ref=b,scope=label,frames=len(section),**res))
 if strict:assert len(summary)==96
 if summary:write(tab/'subsets.csv',summary);write(tab/'subset_points.csv',rows)
 for r in tt:
  c,t,m,b=(r[x]for x in ['cfg','seq','mode','ref'])
  print(c,t,m,b,[(v['scope'],round(v['bd_611_pct'],3)if v['status']=='complete'else v['status'])for v in summary if [v[k]for k in ('cfg','seq','mode','ref')]==[c,t,m,b] and not v['scope'].startswith('drop')])
if __name__=='__main__':profile('strict'in sys.argv)
