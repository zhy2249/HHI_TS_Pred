from twentytwo import *
def main(save=True):
 gaps=[];items=[];layers=[]
 for part in ('train','select'):
  u=by(tab22('frames_'+part),lambda r:r['i'])
  points=by(tab22('outlet_'+part),lambda r:r['i'])
  assert set(u)==set(points)
  for i,r in u.items():
   q=co[i];p={z['name']:z for z in points[i]}
   assert len(r)==int(q['frames']) and all(b['digest']==p['Split21']['digest']for b in r)
   for name,label in [('current','CurrentRow'),('prior','Prior'),('before','Before'),('split','Split21')]:
    assert int(p[label]['payload'])==sum(int(v[name+'Bits'])for v in r)
    assert abs(sum(float(v[name])for v in r)/float(p[label]['cost'])-1)<1.e-10
   def calc(g):
    total=lambda k:sum(int(b[k+'Bits'])for b in g)
    c=total('current')
    return dict(count=len(g),weight=100*c/int(q['bits']),prior=100*(c-total('prior'))/c,late=100*(total('prior')-total('split'))/c,overall=100*(c-total('split'))/c,tail=100*(total('before')-total('split'))/c)
   meta=dict(part=part,i=i,seq=q['seq'],qp=q['qp'],cfg=q['cfg'])
   for key,section in [('first',r[:1]),('later',r[1:]),('all',r),('first16',r[:16]),('later15',r[1:16])]:
    items.append(dict(**meta,segment=key,**calc(section)))
   for k,v in by(r[1:],lambda b:b['tid']).items():layers.append(dict(**meta,tid=k,**calc(v)))
  pool=by([a for a in items if a['part']==part],lambda a:(a['seq'],a['qp']))
  for (seq,qp),v in pool.items():
   if len(v)==5:continue
   assert len(v)==10
   ix={(w['cfg'],w['segment']):w for w in v}
   for metric in ['prior','late','overall','tail']:
    rec=dict(part=part,seq=seq,qp=qp,metric=metric)
    for k in ('first','later','all','first16','later15'):
     a,b=ix['LB',k],ix['RA',k];u=a['weight']/100;w=b['weight']/100;l=a[metric];r=b[metric]
     rec[k+'LB']=l;rec[k+'RA']=r;rec[k+'Gap']=l-r
     rec[k+'Mass']=.5*(u-w)*(l+r);rec[k+'Rate']=.5*(u+w)*(l-r);rec[k+'File']=u*l-w*r
     assert abs(rec[k+'File']-rec[k+'Rate']-rec[k+'Mass'])<1.e-9
    assert abs(rec['laterFile']+rec['firstFile']-rec['allFile'])<1e-9
    rec['netMix']=rec['firstMass']+rec['laterMass'];rec['netRate']=rec['firstRate']+rec['laterRate']
    rec['firstShareLB']=ix['LB','first']['weight'];rec['firstShareRA']=ix['RA','first']['weight']
    gaps.append(rec)
 agg=[]
 for (part,met),v in by(gaps,lambda r:(r['part'],r['metric'])).items():
  sub=by(v,lambda r:r['seq'])
  av=lambda k:mean(mean(r[k]for r in g)for g in sub.values())
  r=dict(part=part,metric=met,n=len(v),clips=len(sub),**{k:av(k)for k in list(v[0])[4:]})
  r['lbBetter']=sum(q['allFile']>0 for q in v)
  key='whole'if met=='overall'else met
  z,=[q for q in tab22('pair_summary')if q['part']==part and q['metric']=='payload']
  assert abs(r['allFile']-float(z[key]))<1e-9
  print(part,met,*[round(r[k],4)for k in ('firstShareLB','firstShareRA','firstFile','laterFile','allFile','netMix','netRate','firstGap','laterGap','first16Gap','later15Gap')])
  agg.append(r)
 lay=report(layers,['count','weight','prior','late','overall','tail'],['part','tid'])
 for name,rows in [('period_points',items),('period_pairs',gaps),('period_summary',agg),('layers',layers),('layer_gains',lay)]:
  if save:save22(name,rows)
  else:assert tab22(name)==[{k:str(v)for k,v in r.items()}for r in rows]
if __name__=='__main__':main()
