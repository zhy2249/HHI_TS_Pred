from thirtytwo import *
import eval32,hold32,choose32,cells32,shape32,adj32,prior32,weigh32,transport32,charge32
from statistics import median
def verify(native=False):
 hold32.analyze(False);eval32.evaluate('readout',False)
 cells32.catalogue(False);choose32.validate(False)
 shape32.evaluate(False);transport32.evaluate(False)
 prior32.settings(False);prior32.assess(save=False);weigh32.evaluate(False);adj32.design(False)
 for k in ('select','check'):
  adj32.evaluate(k,False);charge32.calculate(k,False)
 values=tab32('line')
 assert len(values)==102 and all(sum(int(x[k])for k in ['bad2d','bad1d','clips'])==0 for x in values)
 assert sum(int(x['regular'])+int(x['NST'])for x in values)==56183035
 assert len(tab32('negative'))==15
 for q in tab32('negative'):assert int(q['code'])and not int(q['frames'])
 meta=json.loads((pub32/'frozen.json').read_text())
 for key,d in meta['files'].items():
  if (root/key).exists() or Path(key).suffix not in ('','.o'): assert sha(root/key)==d,key
 audit=tab32('cards');assert [{k:str(v)for k,v in r.items()}for r in meta['audit']]==audit
 for row in audit:
  n=row['label'];cur=[v for v in tab32('members')if v['name']==row['key']]
  assert len(cur)==int(row['tables'])and sum(int(v['size'])for v in cur)==int(row['weights'])
  assert int(row['object'])==((int(row['bytes'])+3*int(row['maxOps'])+11)//4)*4
  header=(work32/n/'Contributions32.inl').read_text()
  slots=set(map(int,re.findall('state.read<([0-9]+),',header)));expect=set();count=0
  for s in cur:expect.add(count);count+=int(s['size'])
  assert slots==expect
  for part,total in [('select',8),('check',35)]:
   a=[v for v in tab32('native_'+part)if v['label']==n];assert len(a)==total
   ref={v['i']:v for v in tab32('project_'+part)if v['name']==row['key']}
   assert all((r['program'],r['checked'],r['digest'],r['payload'])==(row['app'],r['frames'],ref[r['i']]['digest'],ref[r['i']]['payload'])for r in a)
 t=tab32('pilot_time');assert len(t)==168 and all(r['frames']==r['checked']for r in t)
 times=tab32('pilot_points')
 for v in times:
  sample=[r for r in t if r['i']==v['i']and r['cycle']!='0']
  def sec(n):
   q=[r for r in sample if r['label']==n]
   assert sorted(int(r['order'])for r in q)==list(range(6))
   return median(float(r['cpu'])for r in q)
  for ref,key in [('Current','time'),('567','vs567'),('Slim30','vsSlim')]:
   assert abs(float(v[key])-100*sec(v['label'])/sec(ref))<1.e-8
 for v in tab32('pilot_roll'):
  sample=[r for r in times if r['label']==v['label']and v['cfg']in ('all',r['cfg'])]
  for k in ('time','vs567','vsSlim'):assert abs(float(v[k])-mean(float(r[k])for r in sample))<1.e-8
 if native:
  import inspect32,speed32,freeze32
  freeze32.plan(False);speed32.measure(True);speed32.report32(False);inspect32.stability(False)
  for s in ('check','select'):inspect32.verify(s)
 print('verified allocations, chronology, table weights, identities, 129 new stream checks, 15 rejections, 168 timings')
if __name__=='__main__':verify('native'in sys.argv)
