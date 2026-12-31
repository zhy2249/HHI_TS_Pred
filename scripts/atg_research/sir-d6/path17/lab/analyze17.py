from port17 import *
def gen():
 a=names(shift(src('report16.py'))).replace('tab16','tab17').replace('tab15','tab16').replace('save16','save17').replace('pub16','pub17')
 a=sub(a,("targets={'Lean17':'Sum512','Pair17':'Sum384'}","targets={v:'Sum384'for v in ('Pair17','Lean17','One17')}"),("assert len(a)==2","assert len(a)==3"),("'Lean17','Pair17'","'Lean17','Pair17','One17'"))
 a=a[:a.index(" card=")]+"""
 card={v['name']:v for v in tab17('cards')}
 obj={v['label']:v for v in tab17('cost_summary')if v['layout']=='packed'}
 sizes=[mem[x]for x in ('567','Sum384','Sum512')]
 out=[];trace=[]
 for k,z in by(tab17('ctc'),lambda v:v['label']).items():
  p=parent[targets.get(k,k)];r=z[0]
  out.append(dict(label=k,round='SIR-D6-17-R1',identity=r['identity'],model=card[k]['hash']if k in targets else p['model'],edge=p['edge'],selector=p['selector'],parent=p['model']if k in targets else '',reader=r['decoder'],mode='fixed decisions + native'if k in targets else'prior verified',records=len(z),frames=sum(int(y['checked'])for y in z),plan=sha(pub17/'frozen.json')))
  if k not in targets:continue
  b=mem['Sum384'].copy()
  m=int(card[k]['clocks']);mean_array=int(card[k]['mean']);control=int(card[k]['fixed'])
  state=47*(32*(m+2)+1)+32+4
  old=49*(128+1)+32
  drop=38*28+8+2724*(1-mean_array)+old-state
  trace.append(dict(label=k,clocks=m,rows=47,width=16,controller=control,prev_controller=1715,online=state,prev_online=old,bank=0,prev_bank=38*28+8,center=2724*mean_array,prev_center=2724,saved=drop,object=int(obj[k]['bytes'])))
  b.update(label=k,weights=int(b['weights'])-1715+control,cal=int(b['cal'])-49,other_history=int(b['other_history'])-drop,fixed=int(b['fixed'])-1715+control-49,object_extra=int(obj[k]['bytes']))
  assert b['fixed']==sum(int(b[t])for t in ['base','weights','cal','border','selector'])
  sizes.append(b)
 emit('catalog',out);emit('memory',sizes);emit('states',trace)
""" +a[a.index(' curves='):a.index('def sections():')]
 a=a.replace("for k in ['567','Sum512','Sum384','Lean17','Pair17','One17']","for k in ['567','Sum384','Lean17','Pair17','One17']")
 a+="""
def sections():
 a=[]
 for k,f in [('Sum384',work16/'Read16Sum384')]+[(v,work17/('Read17'+v))for v in targets]:
  x=subprocess.check_output(['size','-A',str(f)]).decode()
  def val(p):return sum(int(line.split()[1])for line in x.splitlines()if line.startswith(p))
  a.append(dict(label=k,bytes=f.stat().st_size,text=val('.text'),rodata=val('.rodata'),sha=sha(f)))
 save17('sections',a)
if __name__=='__main__':
 run()
 if len(sys.argv)==1:cost();sections()
"""
 put(lab17/'report17.py',a)
 v=names(shift(base(src('verify16.py'))))
 v=v[v.index('def bvi():'):].replace('==175','==210').replace('==5','==6').replace('BVI 175','BVI 210').replace('==308','==352').replace('matrix16.json','matrix17.json').replace("('Lean17','Pair17')","('Lean17','Pair17','One17')").replace('==9968','==11392').replace('rd16.','rd17.').replace("len(take('negative'))==25","len(take('negative'))==31").replace('198 direct BD curves and 792','275 direct BD curves and 1100').replace("('vsSum512','Sum512'),","").replace(",('vsSum512','Sum512')","").replace(",'vsSum512'","").replace('report16.','report17.')
 v='''from seventeen import *
import seal17,rd17,report17,cost17
take=tab17;dist=pub17;tb=tb17
def guards():
 assert sha(dist/'frozen.json')=='2b41b90fbd86f18d6aabe644fd3538fefe8a6be3217d3780d32d59b1ab505e14'
 seal17.seal();cost17.assess(False)
 assert not ({u['source']for u in take('panel')}&{u['source']for u in co.values()})
 assert len(take('bd'))==275 and len(take('qp'))==1100
 for part in ['train','select']:
  for k in ('17a','17r','19a'):
   a=take('base_'+part+k)
   assert all(co[r['i']]['part']==part for r in a)
 print('fit and development separation, hashes and lookup forms OK')
''' +v
 put(lab17/'verify17.py',v)
if __name__=='__main__':gen()
