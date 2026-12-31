from measure import *
from rd import *
def single():
 clock=rows(tables/'clock_points.csv')
 selected=[];records=[]
 for g in order:
  slow=max([r for r in clock if int(r['group'])==g and int(r['mask'])==mx(g)],key=lambda r:float(r['ratio']))
  k=slow['case'];core0=int(slow['core'])
  seq=[(0,'warm'),(mx(g),'warm')]
  choices=[0,mx(g),-1]
  # Each of six permutations once, no concurrent timing jobs.
  for rnd,v in enumerate(itertools.permutations(choices)):
   seq.extend((i,'S'+str(rnd))for i in v)
  now=[]
  for j,(i,rnd) in enumerate(seq):
   now.append(measure(g,k,i,core0,920+j,rnd))
  records+=now
  def times0(mode):return [s['cpu']for s in now if s['mask']==mode and s['round']!='warm']
  def med0(mode):return stats.median(times0(mode))
  ratios=[a*100/b for a,b in zip(times0(mx(g)),times0(0))]
  rr=dict(group=g,mask=mx(g),method=name(g,mx(g)),case=k,core=core0,main=slow['ratio'],ratio=100*med0(mx(g))/med0(0),vs_fallback=100*med0(mx(g))/med0(-1),single_low=min(ratios),single_high=max(ratios),**{f'S{i+1}':v for i,v in enumerate(ratios)})
  log('recheck',g,k,rr['main'],rr['ratio'],rr['vs_fallback']);selected.append(rr)
 write(tables/'single_check.csv',selected);write(tables/'single_times.csv',records)
if __name__=='__main__':
 while not (tables/'clock_points.csv').is_file():time.sleep(7)
 single()

