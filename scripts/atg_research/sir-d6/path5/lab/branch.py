from five import *
def calc(tag):
 d=take('branch_'+tag);rows=[]
 refold={x['i']:x for x in read(root/'path4/tables'/('verify_'+tag+'.csv'))if x['width']=='8'}
 for (i,q,l),x in by(d,lambda z:(z['i'],z['mode'],z['width'])).items():
  b=co[i];assert b['part']==tag
  assert len(x)==49 and len(set(z['digest']for z in x))==1
  cnt=lambda k:sum(float(v[k])for v in x)
  den=int(b['bits'])
  inc=lambda ids:100*sum(float(v['increment'])for v in x if int(v['task']) in ids)/den
  r=dict(i=i,cfg=b['cfg'],seq=b['seq'],qp=b['qp'],mode=q,width=l,extra=100*cnt('increment')/den,total=100*cnt('total')/den,vs567=100*cnt('host')/den,low=inc(range(4)),syntax=inc([j for j in range(4,37) if j not in [13,14,15,16,31]]),coef=inc([13,14,15,16,31]),ep=inc(range(37,49)),clip=x[0]['clip'],peak=x[0]['peak'],digest=x[0]['digest'])
  assert abs(r['extra']-sum(r[k]for k in ('low','syntax','coef','ep')))<1.e-8
  assert abs(100*float(refold[i]['cur'])/den+r['extra']-r['total'])<1.e-8
  rows.append(r)
 export('branch_'+tag+'_points',rows)
 vals=report(rows,['extra','total','vs567','low','syntax','coef','ep'],['mode','width'])
 for v in vals:
  m=[z for z in rows if all(z[k]==v[k]for k in ['mode','width','cfg'])]
  v.update(wins=sum(r['extra']>1.e-8 for r in m),lo=min(r['extra']for r in m),hi=max(r['extra']for r in m),hard=sum(int(r['clip'])for r in m),peak=max(int(r['peak']) for r in m))
 export('branch_'+tag+'_roll',vals)
 for key,z in by(vals,lambda u:(u['mode'],u['width'])).items():print(*key,*[f"{u['cfg']} {u['extra']:+.5f}({u['wins']})" for u in z])
if __name__=='__main__':calc(sys.argv[1])
