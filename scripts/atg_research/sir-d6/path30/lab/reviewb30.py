from thirty import *
code29={v["i"]:v for v in tab29("review") if v["label"]=="Lean29"}
def review(save=True):
 data=tab30('review');ref={(v['i'],v['label']):v for v in tab28('review')};wide={w["i"]:w for w in tab27("review")if w["label"]=="Joint27"};old4={v['i']:v for v in tab21('bvi_bits')if v['label']=='Current'}
 out=[]
 for i,rows in by(data,lambda r:r['i']).items():
  assert len(rows)==7 and co[i]['part']=='check'
  old={x['label']:x for x in rows}
  for name in ['Current','567','Joint24','Lite28']:
   q=old[name];z=ref[i,name]
   assert z['stream']==q['stream'] and z['bits']==q['bits']and z['payload']==q['payload']
  d=int(co[i]['bits'])
  for q in rows:
   v={k:q[k]for k in ('i','cfg','seq','qp','frames','label')}
   delta=lambda label,metric='fileBits':100*(float(old[label][metric])-float(q[metric]))/d
   out.append(dict(**v,total=delta('Current'),vs567=delta('567'),vs24=delta('Joint24'),vsLite=delta('Lite28'),vsLean=100*(float(code29[i]['fileBits'])-float(q['fileBits']))/d,vs27=100*(float(wide[i]['fileBits'])-float(q['fileBits']))/d,fee=delta('Joint24','nominal'),payload=delta('Joint24','payload'),vsA4=delta('Current')+float(old4[i]['vsA4'])))
 z=report(out,['total','vs567','vs24','vsLite','vsLean','vs27','fee','payload','vsA4'],['label'])
 for a in z:
  g=[x for x in out if x['label']==a['label']and x['cfg']==a['cfg']]
  a.update(wins=sum(x['vsLean']>0 for x in g),minimum=min(x['vsLean']for x in g),maximum=max(x['vsLean']for x in g))
  print(a['label'],a['cfg'],round(a['total'],5),round(a['vsLean'],5),a['wins'])
 for k,u in [('bvi_points',out),('bvi_summary',z)]:
  if save:save30(k,u)
  else:assert tab30(k)==[{x:str(y)for x,y in w.items()}for w in u]
if __name__=='__main__':review()
