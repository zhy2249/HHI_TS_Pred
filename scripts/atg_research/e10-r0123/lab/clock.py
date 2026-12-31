from validate import *
from generate import stages
import random
lanes=[0,2,4,6,8,10]
focus=[(z,g,t)for g in gs for z in ('R0','R1') for t in (0,7)]
focus+=[(z,g,t)for z,g in stages for t in range(1,8)]
focus.extend([('fallback',3,0),('Slim',3,7)])
minor=[(z,g,t)for z in ('R0','R1')for g in gs for t in range(1,7)]
minor+=[('H',g,0)for g in gs]+[('off',0,0)]
current=('Current',0,0)
def verify():
 for k,v in cat.items():
  assert sha(cases[k]['file'])==v['source']and sha(cases[k]['log'])==v['log']
  cfg=proj/'cfg'/('encoder_lowdelay_nx2High.cfg'if v['config']=='LB'else'encoder_randomaccess_nx2High.cfg')
  seq=proj/'cfg/per-sequence'/(v['sequence']+'.cfg')
  assert sha(cfg)==v['config_sha']and sha(seq)==v['seq_sha']
  vid=Path.home()/'videos'/('classC'if v['sequence']=='BQMall'else'classE')/re.search(r'^InputFile\s*:\s*(\S+)',seq.read_text(),re.M)[1]
  unit=int(v['w'])*int(v['h'])*3//2
  with vid.open('rb')as f:
   f.seek(int(v['start'])*unit)
   assert hashlib.sha256(f.read(int(v['frames'])*unit)).hexdigest()==v['raw']
 assert sha(exe('Current',0))=='181aee413cb11bca5a8d504186ae207b000bf9c129b670fb97cdd67adb109603'
 return {(q['case'],q['method']):q['digest']for q in read('r1_points')+read('open_points')}
def sched():
 predicted={r['case']:float(r['cpu'])for r in rows(s1/'tables/decoded.csv')if r['method']=='Current'}
 loads={p:0. for p in lanes};aff={}
 for k in sorted(cat,key=lambda k:-predicted[k]):
  p=min(loads,key=loads.get);loads[p]+=predicted[k];aff[k]=p
 plan=[]
 for num,k in enumerate(cat):
  deck=[(*current,'W'),('R3',3,7,'W')]
  for j in range(2):
   group=focus+([]if j else minor)
   random.Random(271+num*13+j).shuffle(group)
   cards=[current]
   for i in range(0,len(group),14):cards.extend(group[i:i+14]+[current])
   for r in range(2):deck.extend((*z,str(1+2*j+r))for z in (cards[::-1]if r else cards))
  for a,(z,g,t,tag)in enumerate(deck):
   plan.append(dict(case=k,idx=a,stage=z,group=g,task=t,method=title(z,g,t),round=tag,core=aff[k]))
 write(tables/'schedule.csv',plan);log('schedule',len(plan),loads)
 return plan
def timing():
 for _ in range(250):
  if (root/'bin/DecoderOff').exists() and (tables/'small_checks.csv').exists():break
  time.sleep(3)
 assert (root/'bin/DecoderOff').is_file()and(tables/'small_checks.csv').is_file()
 sigs=verify();plan=sched()
 def worker(c):
  ans=[]
  for r in plan:
   if r['core']!=c:continue
   k=r['case'];digest=cat[k]['source']if r['method']in ('Current','off','fallback')else sigs[k,'R3_six'if r['stage']=='Slim'else r['method']]
   z=measure(root/'clock'/k,r['idx'],k,r['stage'],r['group'],r['task'],c,r['round'],digest)
   ans.append(z)
   if len(ans)%80==0:log('progress',c,len(ans),z['kib'])
  return ans
 with cf.ThreadPoolExecutor(6)as pool:v=sum(pool.map(worker,lanes),[])
 assert len(v)==len(plan)
 write(tables/'timings.csv',v);log('OK',len(v),sum(int(r['verified'])for r in v),max(r['kib']for r in v))
if __name__=='__main__':
 if 'plan'in sys.argv:sched()
 else:timing()
