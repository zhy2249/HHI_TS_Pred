from twentyseven import *
def review(save=True):
 fees=[];ref={r['i']:r for r in tab27('select_mark')}
 for i,v in by(tab27('factor'),lambda x:x['i']).items():
  z=co[i];base=v[0];assert z['part']=='select'and base['mode']=='0'and base['digest']==ref[i]['digest']
  assert len(v)==20
  for r in v:
   k=int(r['mode'])
   if k==13:assert all(base[q]==r[q]for q in ('cost','payload','digest'))
   if not k:continue
   n=int(ref[i]['writes']);d=int(ref[i]['single'])
   assert int(r['acted'])==(n if k==1 else d if k==2 else n-d)
   loss=lambda key:100*(float(r[key])-float(base[key]))/int(z['bits'])
   part=[loss('g'+str(j))for j in range(7)];assert abs(sum(part)-loss('cost'))<1e-5
   fees.append(dict(i=i,seq=z['seq'],cfg=z['cfg'],qp=z['qp'],mode=k,payload=loss('payload'),nominal=loss('cost'),first=loss('first'),later=loss('cost')-loss('first'),**{f'g{j}':v for j,v in enumerate(part)},clipped=int(r['saturation'])/int(r['acted'])))
 h=report(fees,'payload nominal first later g0 g1 g2 g3 g4 g5 g6 clipped'.split(),['mode'])
 for k,q in [('factor_items',fees),('factor_summary',h)]:
  if save:save27(k,q)
  else:assert tab27(k)==[{a:str(b)for a,b in r.items()}for r in q]
 for k,q in by(h,lambda z:z['mode']).items():
  if save:print(k,*[round(v[x],6)for x in ('payload','nominal','clipped')for v in q])
 return h
if __name__=='__main__':review()
