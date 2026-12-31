from common import *
def score(part='select',key='q'):
 records=take(key+'_'+part);old={(r['i'],k):r['rows']for k in ['four','shift'] for r in load(('packed'if part=='select'else'held')+'_'+k)}
 pts=[]
 for (i,n,p),z in by(records,lambda v:(v['i'],v['code'],v['prec'])).items():
  r=co[i];factor=100/int(r['bits'])
  assert len(z)==38 and r['part']==part and sum(int(a['n'])for a in z)==int(r['regular'])+int(r['ep'])
  assert len(set(a['digest']for a in z))==1
  if n=='S4':assert z[0]['digest']==old[i,'four'if p=='4'else'shift']
  a={k:r[k]for k in ['cfg','seq','qp','bits','frames']}
  a.update(i=i,label=n,prec=p,base=factor*sum(float(q['base'])for q in z),extra=factor*sum(float(q['delta'])for q in z))
  a['total']=a['base']+a['extra']
  a.update({'r'+x['role']:factor*float(x['delta'])for x in z})
  a['ep']=a['r37'];a['sig']=a['r31'];a['last']=sum(a['r'+str(k)]for k in [10,11,12]);a['amp']=sum(a['r'+str(k)]for k in [13,14,15,16])
  pts.append(a)
 refs={(x['i'],x['prec'],x['label']):x for x in pts}
 for r in pts:
  for v in ['S4','S6']:
   r['vs'+v]=r['extra']-refs[r['i'],r['prec'],v]['extra']
 export(key+'_points_'+part,pts)
 tab=report(pts,['base','extra','total','vsS4','vsS6','last','sig','amp','ep']+['r'+str(i)for i in range(38)],['label','prec'])
 for v in tab:
  sub=[r for r in pts if all(r[k]==v[k]for k in ('label','prec','cfg'))]
  v['wins']=sum(r['extra']>0 for r in sub);v['beat']=sum(r['vsS6']>0 for r in sub)
  v['worst']=min(r['extra']for r in sub);v['min_vsS6']=min(r['vsS6']for r in sub)
 export(key+'_summary_'+part,tab)
 for label,seq in by(tab,lambda x:(x['label'],x['prec'])).items():print(*label,*(f"{v['cfg']} {v['extra']:.5f} +{v['vsS6']:.5f} ({v['beat']}/{v['n']})"for v in seq))
 return pts,tab
if __name__=='__main__':score(*sys.argv[1:])
