from twentyone import *
def test(key='grid',save=True):
 options={v['idx']:v for v in tab21(key+'_plans')}
 ref={v['i']:v for v in tab18('paths')if v['variant']=='3'}
 parts=[];roles=[]
 for i,vals in by(tab21(key+'_raw'),lambda r:r['i']).items():
  b=co[i];assert b['part']=='select'
  r=ref[i];den=int(b['bits'])
  assert len(vals)==len(options)+1
  orig,=[v for v in vals if v['idx']=='-1']
  assert r['hash']==orig['hash']and r['payload']==orig['payload']and abs(float(r['cost'])-float(orig['cost']))<1.e-7
  for v in vals:
   if v['idx']=='-1':continue
   info=options[v['idx']]
   d=lambda t:100.*(float(orig[t])-float(v[t]))/den
   pt=dict(i=i,seq=b['seq'],cfg=b['cfg'],qp=b['qp'],tag=info['tag'])
   parts.append(dict(**pt,nom=d('cost'),fee=d('payload'),first=d('first'),later=d('cost')-d('first'),ep=d('ep'),regular=d('cost')-d('ep')))
   ch={'t'+str(j):d('t'+str(j))for j in range(49)}
   assert abs(sum(ch.values())-d('cost'))<1e-6
   roles.append(dict(**pt,**ch))
 fields=['nom','fee','first','later','ep','regular']
 out=report(parts,fields,['tag']);clips=report(parts,fields,['tag','seq'])
 for r in out:
  a=[u for u in clips if u['tag']==r['tag']and u['cfg']==r['cfg']];assert len(a)==4
  f=[u['fee']for u in a];r.update(wins=sum(v>0 for v in f),low=min(f),high=max(f))
 for tag,rr in [('points',parts),('summary',out),('sources',clips),('tasks',report(roles,list(ch),['tag']))]:
  if save:save21(key+'_'+tag,rr)
  else:assert tab21(key+'_'+tag)==[{k:str(a)for k,a in r.items()}for r in rr]
 for tag,z in by(out,lambda r:r['tag']).items():
  print(tag,*[round(u[k],5) for u in z for k in ('nom','fee')],sum(u['wins']for u in z))
 return out
if __name__=='__main__':test(*sys.argv[1:])
