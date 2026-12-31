from nine import *
def run(write=True):
 v=tab9('kernel9');assert len(v)==336
 ref={(q['i'],'Proj4'):q['digest']for q in tab9('observed_select')}
 ref.update({(q['i'],q['label']):q['digest']for q in tab9('verified_select')})
 out=[]
 for i,rows in by(v,lambda r:r['i']).items():
  g=co[i];assert g['part']=='select'and len(rows)==42
  t=by([q for q in rows if q['cycle']!='0'],lambda q:q['label'])
  speed=lambda k:median(float(r['ns'])for r in t[k])
  for label,parts in t.items():
   n,k=label.split('-')
   assert len(parts)==6 and sorted(int(x['order'])for x in parts)==list(range(6))
   assert all(x['digest']==ref[i,n]and abs(float(x['ns'])-1e9*float(x['secs'])/int(x['n']))<1e-6 for x in parts)
   out.append(dict(i=i,seq=g['seq'],cfg=g['cfg'],qp=g['qp'],model=n,form=k,ns=speed(label),vs_own=100*speed(label)/speed(n+'-generic'),vs_direct=100*speed(label)/speed('Proj4-direct'),vs_original=100*speed(label)/speed('Proj4-generic')))
 z=report(out,['ns','vs_own','vs_direct','vs_original'],['model','form'])
 merged=[]
 for (n,k),p0 in by(out,lambda q:(q['model'],q['form'])).items():
  r=dict(model=n,form=k,**{j:mean(w[j]for w in p0) for j in ['ns','vs_own','vs_direct','vs_original']})
  merged.append(r)
  print(n,k,*[round(r[j],3)for j in ['ns','vs_own','vs_direct','vs_original']])
 for k,rows in [('kernel_points',out),('kernel_scope',z),('kernel_all',merged)]:
  if write:save9(k,rows)
  else:assert tab9(k)==[{k:str(v)for k,v in row.items()}for row in rows]
if __name__=='__main__':run()
