from twentysix import *
def store(name,v,save):
 if save:save26(name,v)
 else:assert tab26(name)==[{a:str(t)for a,t in r.items()}for r in v],name
def sizes():
 from ctc26 import decoders,frozen
 out=[]
 for tag in ['Current','567','Joint24',*frozen]:
  f=work24/'ready/Joint24/ReadJoint24' if tag=='Joint24'else decoders[tag]
  v=subprocess.check_output(['size','-A',f],text=True)
  s={a.split()[0]:int(a.split()[1])for a in v.splitlines()if a.startswith('.')}
  x,y=-1,-1
  if tag not in ('Current','567'):
   obj=f.parent/'compute.o'
   r=subprocess.check_output(['nm','-CS',obj],text=True)
   size=lambda key:sum(int(t.split()[1],16)for t in r.splitlines()if t.endswith(key))
   x,y=size('mapped24::odds'),size('::oddsRatio')
   assert x==196 and y==0
  out.append(dict(label=tag,size=f.stat().st_size,code=s['.text'],rodata=s['.rodata'],bss=s['.bss'],new_odds=x,old_odds=y,program=sha(f)))
 save26('sections',out)
def results(save=True):
 old={r['label']:r for r in tab25('catalog')}
 mem=[r for r in tab25('memory')if r['label']in ('567','Pulse23','Joint24','Wave18','Sum512','Fold24')]
 terms={q['name']:q for q in tab26('cards')}
 m=next(r for r in mem if r['label']=='Joint24')
 for name,c in terms.items():
  z=m.copy();u,=[q for q in tab26('layout')if q['label']==name]
  assert u['parent']==m['object_extra']
  z.update(label=name,weights=int(c['bank'])+2256+108,object_extra=u['object'],fixed=c['fixed'])
  assert int(z['fixed'])==sum(int(z[k])for k in ('base','weights','cal','border','selector','signs'))
  mem.append(z)
 catalog=[];stage=sha(pub26/'frozen.json')
 for name,q in by(tab26('ctc'),lambda r:r['label']).items():
  assert len(q)==44 and sum(int(v['frames'])for v in q)==1424
  ident,={v['identity']for v in q};key,={v['decoder']for v in q}
  if name in old:
   assert key==old[name]['program'];src=old[name]['weights'];phase='reused'
  else:
   src=terms[name]['digest'];phase='checked'
  catalog.append(dict(label=name,signal=ident,program=key,plan=stage,status=phase,points=len(q),frames=1424,weights=src))
 stats=[]
 for k,g in by([v for v in tab26('bd')if v['label']in terms],lambda v:(v['label'],v['ref'],v['cfg'])).items():
  a=[float(v['bd_611_pct'])for v in g]
  loo=[mean(a[:j]+a[j+1:])for j in range(len(a))]
  stats.append(dict(label=k[0],ref=k[1],cfg=k[2],n=len(a),wins=sum(v<0 for v in a),mean=mean(a),best=min(a),worst=max(a),low=min(loo),high=max(loo)))
 for key,rows in [('memory',mem),('catalog',catalog),('stability',stats)]:store(key,rows,save)
if __name__=='__main__':
 sizes()
 if (tb26/'bd.csv').exists():results()
