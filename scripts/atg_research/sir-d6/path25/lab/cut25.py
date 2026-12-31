from twentyfive import *
def totals(save=True):
 raw=tab25("cut")
 ref={r['i']:r for r in tab25("charge_select")if r['mask']=='0'}
 rows=[]
 for i,v in by(raw,lambda r:r['i']).items():
  r=v[0];assert r['digest']==ref[i]['digest']and r['payload']==ref[i]['payload']and r['disable']=='0'
  z=co[i]
  for q in v:
   f=lambda key:100*(float(q[key])-float(r[key]))/int(z['bits'])
   a=[f('s'+str(j))for j in range(8)]
   rows.append(dict(i=i,seq=z['seq'],cfg=z['cfg'],qp=z['qp'],disable=q['disable'],nominal=f('cost'),payload=f('payload'),sig=a[0],one=a[1],suffix=sum(a[2:]),outside=f('cost')-sum(a),first=f('first')))
 y=report(rows,'nominal payload sig one suffix outside first'.split(),['disable'])
 if save:
  for k,x in by(y,lambda r:r['disable']).items():print(k,*[round(t[u],4)for u in ('payload','outside')for t in x])
 for key,g in [('cut_points',rows),('cut_summary',y)]:
  if save:save25(key,g)
  else:assert tab25(key)==[{a:str(b)for a,b in r.items()}for r in g]
if __name__=='__main__':totals()
