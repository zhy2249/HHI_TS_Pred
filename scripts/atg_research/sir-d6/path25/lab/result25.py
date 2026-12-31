from twentyfive import *
import numpy as np,math
def derived():
 a=(lab24/'rate24.py').read_text().replace('twentyfour','twentyfive').replace('ctc24','ctc25').replace('tab24','tab25').replace('save24','save25').replace('tab23','tab24').replace('Pulse23','Joint24').replace("['Axis24','Fold24','Band24','Joint24']","['Keep25','Entry25','Side25','Path25']")
 put(lab25/'rate25.py',a)
def store(name,v,save):
 if save:save25(name,v)
 else:assert tab25(name)==[{a:str(t)for a,t in r.items()}for r in v],name
def bounds(save=True):
 p=np.fromfile(work25/'pool.i16','<i2').reshape(-1,130).astype(int)
 f=np.fromfile(work25/'motion.i16','<i2').reshape(-1,16,2).astype(int)
 out=[]
 for q in tab25('cards')[1:]:
  z=p[int(q['law'])];x=z[:128].reshape(2,64)
  a,b=(128*abs(x)).sum(axis=1)
  n=int(q['g']);idx,g=f[int(q['loop']),:n].T
  raw=abs(z[128])*55
  # In the ideal continuous fixed-path model only. This is the rank-one lower eigenvalue test.
  top=math.log(2)*6/2**20*sum((8*g)**2/(1+np.where(idx<56,31/32,2047/2048)))
  cap=max(int(a),int(b),int((a+32)//64+5*((b+32)//64)+4096+raw),int(32768*sum(8*g)))
  assert cap<2**31-128 and top<1
  out.append(dict(label=q['name'],absA=a,absB=b,absRaw=raw,absPrior=sum(8*g)*32768,absProduct=6138*8*max(g,default=0),maxLane=max(g,default=0)*8,limit=top))
 store('bounds',out,save)
 steps=[];tot=[]
 for k in ('train','select'):
  v={r['i']:r for r in tab25('bank_'+k)}
  for r in tab25('stem_'+k):
   i=r['i'];z=co[i];a=int(r['first']);b=int(r['suffix']);c=int(v[i]['n']);m=int(z['regular'])+int(z['ep'])
   assert c<=b<=6*c and c<=a and b==sum(int(t['n'])for t in tab25('tasks_'+k)if t['i']==i and t['task']in ('14','15','16'))
   steps.append(dict(part=k,i=i,seq=z['seq'],cfg=z['cfg'],qp=z['qp'],events=m,first=a,second=c,suffix=b,dense=b*100/m,begin=c*100/m,late=(b-c)*100/m,reach=100*c/a,tables=8*b/m,tests=47*b/m,saved=100*(b-c)/b))
  s=[u for u in steps if u['part']==k]
  assert sum(u['suffix']for u in s)==sum(int(q['n'])for q in tab25('differences')if q['part']==k and int(q['k'])>=2)
  for cfg in ('LB','RA'):
   t=[x for x in s if x['cfg']==cfg]
   tot.append(dict(part=k,cfg=cfg,**{z:sum(r[z]for r in t)for z in ['events','first','second','suffix']}))
 for a,y in [('steps',steps),('volume',tot),('operations',report(steps,'dense begin late reach tables tests saved'.split(),['part']))]:store(a,y,save)
def sizes():
 from ctc25 import decoders,frozen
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
 save25('sections',out)
def results(save=True):
 old={r['label']:r for r in tab24('catalog')}
 mem=[r for r in tab24('memory')if r['label']in ('567','Pulse23','Joint24','Wave18','Sum512','Fold24')]
 terms={q['name']:q for q in tab25('cards')}
 m=next(r for r in mem if r['label']=='Joint24')
 for name,c in terms.items():
  z=m.copy();u,=[q for q in tab25('layout')if q['label']==name]
  assert u['parent']==m['object_extra']
  z.update(label=name,weights=int(c['bank'])+108,object_extra=u['object'],fixed=c['fixed'])
  assert int(z['fixed'])==sum(int(z[k])for k in ('base','weights','cal','border','selector','signs'))
  mem.append(z)
 catalog=[];stage=sha(pub25/'frozen.json')
 for name,q in by(tab25('ctc'),lambda r:r['label']).items():
  assert len(q)==44 and sum(int(v['frames'])for v in q)==1424
  ident,={v['identity']for v in q};key,={v['decoder']for v in q}
  if name in old:
   assert key==old[name]['program'];src=old[name]['weights'];phase='reused'
  else:
   src=terms[name]['digest'];phase='checked'
  catalog.append(dict(label=name,signal=ident,program=key,plan=stage,status=phase,points=len(q),frames=1424,weights=src))
 stats=[]
 for k,g in by([v for v in tab25('bd')if v['label']in terms],lambda v:(v['label'],v['ref'],v['cfg'])).items():
  a=[float(v['bd_611_pct'])for v in g]
  loo=[mean(a[:j]+a[j+1:])for j in range(len(a))]
  stats.append(dict(label=k[0],ref=k[1],cfg=k[2],n=len(a),wins=sum(v<0 for v in a),mean=mean(a),best=min(a),worst=max(a),low=min(loo),high=max(loo)))
 for key,rows in [('memory',mem),('catalog',catalog),('stability',stats)]:store(key,rows,save)
if __name__=='__main__':
 derived();sizes();bounds()
 if (tb25/'bd.csv').exists():results()
