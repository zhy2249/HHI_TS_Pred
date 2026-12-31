from port15 import *
def audit():
 s=src('audit13.py')
 top=s[:s.index(' catalogs=')].replace('thirteen','fifteen').replace('from seal13 import models as modes','modes=("Arc384","Arc512")').replace('save13','save15').replace('tab13','tab15')
 top+="""
 layout={z['label']:z for z in tab15('layout')}
 base={z['label']:z for z in tab13('catalog')}
 sizes=[v for v in tab13('memory')if v['label']in ('567','PrismS','PrismH')]
 out=[]
 for k,z in by(tab15('ctc'),lambda v:v['label']).items():
  a=base[k if k not in modes else 'PrismS'];w=z[0]
  out.append(dict(label=k,round='SIR-D6-15-R1',identity=w['identity'],model=layout[k]['digest'] if k in modes else a['model'],edge=a['edge'],selector=a['selector'],parent=sha(pub13/'frozen.json') if k in modes else '',reader=w['decoder'],mode='integrated integer replay + native'if k in modes else'prior verified',records=len(z),frames=sum(int(h['checked']) for h in z),plan=sha(pub15/'frozen.json')))
  if k in modes:
   t=layout[k];v=next(h for h in sizes if h['label']=='PrismS').copy()
   v.update(label=k,weights=int(t['net'])+1715+108,cal=321,fixed=int(t['fixed']),other_history=int(v['other_history'])+4,object_extra=next(q['object']for q in tab15('verified_check')if q['label']==k))
   assert sum(int(v[q])for q in ['base','weights','cal','border','selector'])==int(v['fixed'])
   sizes.append(v)
 emit('memory',sizes);emit('catalog',out)
"""
 tail=s[s.index(' curve='):].replace('save13','save15').replace('tab13','tab15').replace("'567','Axis8','PrismS','PrismH'","'567','PrismS','Arc384','Arc512'").replace("('12',work12,['Read12','obj/core.o']),('13',work13,['Read13','obj/core.o'])","('13',work13,['Read13','obj/core.o']),('15',work15,['Read15','obj/core.o'])")
 put(lab15/'audit15.py',top+tail)
def verify():
 z=names(new(src('verify13.py')))
 z=z[z.index('def bvi():'):].replace('path12/tables','path13/tables').replace('rd13','rd15').replace('matrix13','matrix15').replace("len(take('negative'))==19","len(take('negative'))==21").replace('audit13','audit15').replace('fees13','fees15')
 put(lab15/'verify15.py','''from fifteen import *
import seal15,rd15,fees15,audit15
take=tab15;dist=pub15;tb=tb15
def guards():
 assert sha(dist/'frozen.json')=='adeab982e213117ee83b5a863bf7c7b3a848f3202d1d5a02fdbe1ed9113df31c'
 seal15.seal()
 assert not ({u['source'] for u in take('panel')}&{u['source'] for u in co.values()})
 assert len(take('s2_points'))==875
 for q in take('layout'):
  assert int(q['net'])==sum(int(q[k])for k in ('keys','inputs','record','remaining'))
  assert int(q['net'])==(work15/(q['label']+'.dat')).stat().st_size
 print('input split, compact joint integer readout and layout OK')
'''+z)
if __name__=='__main__':audit();verify()
