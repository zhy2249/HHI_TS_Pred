from twentyeight import *
def store(name,v,save):
 if save:save28(name,v)
 else:assert tab28(name)==[{a:str(t)for a,t in r.items()}for r in v],name
def sizes():
 from ctc28 import decoders,frozen
 out=[]
 for tag in ['Current','567','Joint27',*frozen]:
  f=decoders[tag]
  v=subprocess.check_output(['size','-A',f],text=True)
  s={a.split()[0]:int(a.split()[1])for a in v.splitlines()if a.startswith('.')}
  x,y=-1,-1
  if tag not in ('Current','567'):
   obj=f.parent/('RouteBin.o' if tag in frozen else 'compute.o')
   r=subprocess.check_output(['nm','-CS',obj],text=True)
   size=lambda key:sum(int(t.split()[1],16)for t in r.splitlines()if t.endswith(key))
   x,y=size('mapped24::odds'),size('::oddsRatio')
   assert x==196 and y==0
  out.append(dict(label=tag,size=f.stat().st_size,code=s['.text'],rodata=s['.rodata'],bss=s['.bss'],new_odds=x,old_odds=y,program=sha(f)))
 save28('sections',out)
def results(save=True):
 old={r['label']:r for r in tab27('catalog')}
 mem=[r for r in tab27('memory')if r['label']in ('567','Pulse23','Joint24','Wave18','Sum512','Fold24','Wide26','Mid26','Slim26','Joint27','Cell27')]
 terms={q['name']:q for q in tab28('cards')}
 for label,c in terms.items():
  u,=[q for q in tab28('layout')if q['label']==label];assert c['params']==u['bank'] and c['state']==u['live']
  z=dict(label=label,base=c['base'],weights=c['params'],cal=0,border=0,selector=0,fixed=c['fixed'],counters=0,other_history=c['state'],upper=0,object_extra=int(c['params'])+int(c['state']),selector_obj=0,signs=0)
  assert int(z['fixed'])==int(z['base'])+int(z['weights'])
  mem.append(z)
 catalog=[];stage=sha(pub28/'frozen.json')
 for name,q in by(tab28('ctc'),lambda r:r['label']).items():
  assert len(q)==44 and sum(int(v['frames'])for v in q)==1424
  ident,={v['identity']for v in q};key,={v['decoder']for v in q}
  if name in old:
   assert key==old[name]['program'];src=old[name]['weights'];phase='reused'
  else:
   src=terms[name]['digest'];phase='checked'
  catalog.append(dict(label=name,signal=ident,program=key,plan=stage,status=phase,points=len(q),frames=1424,weights=src))
 stats=[]
 for k,g in by([v for v in tab28('bd')if v['label']in terms],lambda v:(v['label'],v['ref'],v['cfg'])).items():
  a=[float(v['bd_611_pct'])for v in g]
  loo=[mean(a[:j]+a[j+1:])for j in range(len(a))]
  stats.append(dict(label=k[0],ref=k[1],cfg=k[2],n=len(a),wins=sum(v<0 for v in a),mean=mean(a),best=min(a),worst=max(a),low=min(loo),high=max(loo)))
 for key,rows in [('memory',mem),('catalog',catalog),('stability',stats)]:store(key,rows,save)
if __name__=='__main__':
 sizes()
 if (tb28/'bd.csv').exists():results()
