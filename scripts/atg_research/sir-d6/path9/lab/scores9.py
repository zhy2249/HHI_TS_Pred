from nine import *
def score(tag):
 v=tab9(tag+'_test');orig={r['i']:r for r in tab9('observed_select')}
 for r in v:
  i=r['i'];u=co[i];assert u['part']=='select'
  assert abs(float(orig[i]['cost'])-float(r['cost'])-float(r['bits']))<1e-3
  if r['model']=='base':assert orig[i]['digest']==r['hash']and r['bits']=='0'
  r.update(seq=u['seq'],cfg=u['cfg'],qp=u['qp'],changed=100*int(r['change'])/int(r['n']))
  for k in ('bits','control','coeff','ep'):r[k]=100*float(r[k])/int(u['bits'])
 q=report(v,['bits','control','coeff','ep','changed'],['model'])
 for r in q:
  x=[z['bits']for z in v if r['cfg']==z['cfg']and r['model']==z['model']]
  assert len(x)==r['n']and r['clips']==4
  r.update(win=sum(k>0 for k in x),low=min(x),high=max(x))
 save9(tag+'_score',q)
 for k,z in by(q,lambda r:r['model']).items():print(k,*[round(v[h],6)for v in z for h in ('bits','changed','win')])
if __name__=='__main__':score(sys.argv[1])
