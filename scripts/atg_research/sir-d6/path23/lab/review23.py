from twentythree import *
def review(save=True):
 data=tab23('review');ref={(v['i'],v['label']):v for v in tab21('bvi_bits')}
 out=[]
 for i,rows in by(data,lambda r:r['i']).items():
  assert len(rows)==7 and co[i]['part']=='check'
  old={x['label']:x for x in rows}
  for name in ['Current','567','Split21']:
   q=old[name];z=ref[i,name]
   assert z['digest']==q['stream'] and z['no_sei']==q['bits']and z['payload']==q['payload']
  d=int(co[i]['bits'])
  for q in rows:
   v={k:q[k]for k in ('i','cfg','seq','qp','frames','label')}
   delta=lambda label,metric='fileBits':100*(float(old[label][metric])-float(q[metric]))/d
   out.append(dict(**v,total=delta('Current'),vs567=delta('567'),vs21=delta('Split21'),fee=delta('Split21','nominal'),payload=delta('Split21','payload'),vsA4=delta('Current')+float(ref[i,'Current']['vsA4'])))
 z=report(out,['total','vs567','vs21','fee','payload','vsA4'],['label'])
 for a in z:
  g=[x for x in out if x['label']==a['label']and x['cfg']==a['cfg']]
  a.update(wins=sum(x['vs21']>0 for x in g),minimum=min(x['vs21']for x in g),maximum=max(x['vs21']for x in g))
  print(a['label'],a['cfg'],round(a['total'],5),round(a['vs21'],5),a['wins'])
 for k,u in [('bvi_points',out),('bvi_summary',z)]:
  if save:save23(k,u)
  else:assert tab23(k)==[{x:str(y)for x,y in w.items()}for w in u]
if __name__=='__main__':review()
