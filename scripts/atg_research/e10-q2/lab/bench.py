from native import *
import random,fcntl
cores={q['case']:int(q['core'])for q in nj('schedule')}
assert set(cores)==set(main) and set(cores.values())==set(range(0,12,2))
primary=['Current','Previous']+[t+'-'+s for s in ('06','14','Pair','F')for t in ('R','S','K','V')]
extra='Current R-Pair R-F T-Pair P-Pair G-Pair J-Pair A-Pair H-Pair SK-Pair KS-Pair T-F P-F SK-F KS-F J-F A-F H-F'.split()
rounds={'main':6,'extra':2}
def tasks():
 a=[]
 for i,(k,c)in enumerate(cores.items()):
  n=0
  def add(block,r,t):
   nonlocal n
   a.append(dict(case=k,core=c,serial=n,block=block,round=r,name=t));n+=1
  for t in ('Current','R-F'):add('main',0,t)
  for j in range(3):
   rng=random.Random(322731+17*i+j)
   sets=[['Current','Previous']]+[[t+'-'+s for t in ['R','S','K','V']]for s in ('06','14','Pair','F')]
   rng.shuffle(sets)
   for z in sets:rng.shuffle(z)
   q=sum(sets,[]);assert set(q)==set(primary)
   for t in q:add('main',j*2+1,t)
   for t in q[::-1]:add('main',j*2+2,t)
  deck=extra.copy();random.Random(330792+i).shuffle(deck)
  for t in deck:add('extra',1,t)
  for t in deck[::-1]:add('extra',2,t)
 return a
def go():
 agenda=tasks();write(tables/'schedule.csv',agenda)
 for k in main:
  for t in set(primary+extra):
   a='R-F'if t=='Previous'else real(t);assert a==t or t=='Previous'
   assert sha(stream0(a,k))==record[a,k]['digest']
 assert sha(dec)==rd(tables/'guard.json')['new']
 assert sha(previous)==rd(tables/'guard.json')['old']
 log('start',len(agenda))
 def lane(c):
  rows0=[]
  for t in agenda:
   if t['core']!=c:continue
   k=t['case'];z=verify(t['name'],k,root/'clock'/k,str(t['serial']),c)
   assert z['frames']==int(cases[k]['frames'])and not z['status']
   rows0.append(dict(block=t['block'],round=t['round'],serial=t['serial'],**z))
   if len(rows0)%100==0 or t['serial']in(109,145):log(c,k,t['serial'],len(rows0))
  return rows0
 with cf.ThreadPoolExecutor(6)as pool:out=sum(pool.map(lane,sorted(set(cores.values()))),[])
 write(tables/'cpu.csv',out);log('finished',len(out),max(r['kib'] for r in out))
if __name__=='__main__':
 with (root/'work/bench.lock').open('a')as f:
  fcntl.flock(f.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB);go()
