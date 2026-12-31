from twentyfour import *
def buildfiles():
 src=(lab23/'rate23.py').read_text().replace('twentythree','twentyfour').replace('ctc23','ctc24').replace('tab23','tab24').replace('save23','save24').replace("tab22('ctc_frames')","tab23('frames')")
 src=src.replace("['Pulse23','Trim23','Small23','Mini23']","['Axis24','Fold24','Band24','Joint24']").replace('Split21','Pulse23')
 put(lab24/'rate24.py',src)
def results(save=True):
 old={r['label']:r for r in tab23('catalog')}
 mem=[r for r in tab23('memory')if r['label']in ('567','Wave18','Pulse23','Trim23','Small23','Mini23','Fuse22','Sum512')]
 terms={q['name']:q for q in tab24('cards')}
 m=next(r for r in mem if r['label']=='Pulse23')
 for name,c in terms.items():
  z=m.copy();b,={r['object']for r in tab24('packed')if r['label']==name}
  z.update(label=name,base=int(m['base'])-192,weights=int(c['bank'])+2256+108,object_extra=b,fixed=c['fixed'])
  assert int(z['fixed'])==sum(int(z[k])for k in ('base','weights','cal','border','selector','signs'))
  mem.append(z)
 catalog=[];stage=sha(pub24/'frozen.json')
 for name,q in by(tab24('ctc'),lambda r:r['label']).items():
  assert len(q)==44 and sum(int(v['frames'])for v in q)==1424
  ident,={v['identity']for v in q};key,={v['decoder']for v in q}
  if name in old:
   assert key==old[name]['program'];src=old[name]['weights'];phase='reused'
  else:
   src=terms[name]['digest'];phase='checked'
  catalog.append(dict(label=name,signal=ident,program=key,plan=stage,status=phase,points=len(q),frames=1424,weights=src))
 stats=[]
 for k,g in by([v for v in tab24('bd')if v['label']in terms],lambda v:(v['label'],v['ref'],v['cfg'])).items():
  a=[float(v['bd_611_pct'])for v in g]
  loo=[mean(a[:j]+a[j+1:])for j in range(len(a))]
  stats.append(dict(label=k[0],ref=k[1],cfg=k[2],n=len(a),wins=sum(v<0 for v in a),mean=mean(a),best=min(a),worst=max(a),low=min(loo),high=max(loo)))
 paid=[]
 for q in tab24('packed'):
  n=q['label'];i=q['i'];a=co[i]
  v=next(z for z in tab24('post')if z['i']==i and z['id']==terms[n]['variant'])
  assert all(v[k]==q[k]for k in ['digest','cost','payload'])
  paid.append(dict(label=n,i=i,seq=a['seq'],cfg=a['cfg'],n=q['n'],paths=q['paths'],thresholds=q['stages'],avoided=int(q['stages'])-int(q['paths'])))
 jobs=[('memory',mem),('catalog',catalog),('stability',stats),('reuse',paid)]
 for key,rows in jobs:
  if save:save24(key,rows)
  else:assert tab24(key)==[{t:str(q)for t,q in v.items()} for v in rows]
def sizes():
 from ctc24 import decoders,frozen
 out=[]
 for tag in ('Current','567','Pulse23','Exact24',*frozen):
  f=work24/'ReadExact24' if tag=='Exact24'else decoders[tag]
  v=subprocess.check_output(['size','-A',f],text=True)
  s={a.split()[0]:int(a.split()[1])for a in v.splitlines()if a.startswith('.')}
  out.append(dict(label=tag,size=f.stat().st_size,code=s['.text'],rodata=s['.rodata'],bss=s['.bss'],program=sha(f)))
 save24('sections',out)
if __name__=='__main__':
 buildfiles()
 if (tb24/'ctc.csv').exists():results();sizes()
