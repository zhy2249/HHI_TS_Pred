from native import *
import random,fcntl
cores={q['case']:int(q['core'])for q in nj('schedule')}
assert set(cores)==set(main)and set(cores.values())==set(range(0,12,2))
measure=[r['name']for r in menu if r['role']in ('solo','drop','group','groupN')]+['Previous','Internal','N','Q']
assert len(measure)==32
def tasks():
 a=[]
 for ix,(k,cpu) in enumerate(cores.items()):
  serial=0
  def add(r,t):
   nonlocal serial
   a.append(dict(case=k,core=cpu,trial=serial,round=r,name=t))
   serial+=1
  for t in ('Current','Full','Empty'):add(0,t)
  for j in (0,1):
   b=measure[:];random.Random(231415+ix*233+j*1023).shuffle(b)
   # Interleave two sets of references; reverse each order on the paired round.
   base=['Current','Full','Empty']
   base=base[(ix+j)%3:]+base[:(ix+j)%3]
   b=b[:6]+base+b[6:22]+base[::-1]+b[22:]
   for r0,seq in enumerate([b,b[::-1]]):
    for t in seq:add(1+j*2+r0,t)
 return a
def go():
 agenda=tasks();write(tables/'schedule.csv',agenda)
 for k in main:
  for t in set(measure+['Current','Full','Empty']):
   n='Full'if t=='Previous'else'Current'if t=='Internal'else t
   assert sha(stream0(n,k))==record[n,k]['digest']
 assert sha(dec)==rd(tables/'guard.json')['new']
 assert sha(previous)==rd(tables/'guard.json')['old']
 log('start',len(agenda),'rounds=4')
 def lane(core):
  a=[]
  for t in agenda:
   if t['core']!=core:continue
   k=t['case'];rec=verify(t['name'],k,root/'clock'/k,str(t['trial']),core)
   assert rec['frames']==int(cases[k]['frames'])and rec['status']==0
   a.append(dict(round=t['round'],trial=t['trial'],**rec))
   if len(a)%80==0 or t['trial']==154:log(core,len(a),k,t['trial'])
  return a
 with cf.ThreadPoolExecutor(6)as pool:v=sum(pool.map(lane,range(0,12,2)),[])
 assert len(v)==len(agenda)
 write(tables/'cpu.csv',v);log('finished',len(v),max(r['kib']for r in v))
if __name__=='__main__':
 with (root/'work/clock.lock').open('a')as f:
  fcntl.flock(f.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB);go()

