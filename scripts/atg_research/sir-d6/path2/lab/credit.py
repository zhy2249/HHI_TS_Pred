from common import *
def derive():
 sources={x['cid']:x for x in take('panel')}
 z=read(wk/'ctc/path2/work/credit.csv')
 assert len(z)==44*38*2
 old={(a['cid'],a['label']):a for a in take('ctc')}
 for i,part in by(z,lambda q:q['i']).items():
  assert len(part)==76
  for k in ['Current','567','A4','Flux8','Mix4']:
   key=k if k!='567'else 'host'
   assert abs(float(old[i,k]['nominal'])-sum(float(x[key])for x in part))<1e-3
 attrs=read(d5/'tables/targets.csv')+[dict(key='EP',unit='EP',label='旁路')]
 rows=[]
 for (i,role),data in by(z,lambda x:(x['i'],x['role'])).items():
  s=sources[i];a=attrs[int(role)]
  amount=lambda k:100*sum(float(q[k])for q in data)/int(s['ref_bits'])
  head=lambda k:100*sum(float(q[k])for q in data if q['head']=='1')/int(s['ref_bits'])
  active=amount('host')-amount('Flux8');gap=amount('A4')-amount('Flux8')
  rows.append(dict(i=i,cfg=s['cfg'],seq=s['seq'],qp=s['qp'],key=a['key'],unit=a['unit'],title=a['label'],base=amount('Current')-amount('host'),A4=amount('host')-amount('A4'),Flux8=active,Mix4=amount('host')-amount('Mix4'),delta=gap,first=head('A4')-head('Flux8'),rest=gap-(head('A4')-head('Flux8'))))
 tab=report(rows,['base','A4','Flux8','Mix4','delta','first','rest'],['key','unit','title']);export('ctc_credit',tab)
 unit=[]
 for (c,k),arr in by(tab,lambda v:(v['cfg'],v['unit'])).items():
  unit.append(dict(cfg=c,unit=k,**{q:sum(x[q]for x in arr)for q in ['base','A4','Flux8','Mix4','delta','first','rest']}))
 export('ctc_units',unit)
 for c,ls in by(unit,lambda q:q['cfg']).items():
  print(c,[(k,round(sum(q[k]for q in ls),6))for k in ('base','A4','Flux8','delta','first','rest')])
  print(sorted([(q['unit'],round(q['delta'],6))for q in ls],key=lambda a:a[1]))
if __name__=='__main__':derive()
