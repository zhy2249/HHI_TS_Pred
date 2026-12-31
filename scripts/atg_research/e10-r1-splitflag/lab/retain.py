from extend import *
from store0 import pilots
def go():
 deck=extended()[149:];assert len(deck)==65
 # Recreate only missing streams. Confirm identical posthoc SPS IDs and hashes.
 new=[t for t in deck if t['short']=='Signal' or t['short'] in ('Full-U6','Six-U6','N1-U6')]
 prior=idx(get('post_points')+get('diag_points'),'case','short')
 for group,arm0 in [('all',deck),('new',new)]:emit([arm(65535,'Current',set())]+arm0,meta/(group+'-ext.list'))
 def lane(i):
  out=[]
  for k in list(windows)[i::2]:
   tag='all' if k in pilots else 'new';q=deck if tag=='all' else new
   a=play(k,i*2,q,'ext',meta/(tag+'-ext.list'),lambda r:True)
   for z in a:
    if z['short']=='Signal':assert int(z['bits'])-int(z['ref_bits'])==int(z['header']);out.append(z)
    else:assert prior[k,z['short']]['digest']==z['digest']
  return out
 with cf.ThreadPoolExecutor(2)as th:a=sum(th.map(lane,range(2)),[])
 write(tables/'signal_points.csv',a)
def positions():
 import rate,play as actor
 new=get('post_plan');lhs=get('check_cases');cases0=rd(S/'metadata/inputs.json')
 def file2(k):
  r=cases0[k];return Path(r['file']),S/'traces'/k/'events.dat',r['md5'],'extra'
 for r in lhs:
  k=r['case'];windows[k]=r;catalog0[k,'N1.1-C']=r
 for r in get('check_capture'):source0[r['case'],]=r
 actor.files=file2;actor.path0=lambda k:root/'work'/k/'banks.dat'
 def lane(i):return sum((play(t['case'],2*i,new,'ext-check',meta/'post.list',lambda t:t['short']in ('U5','U6','Full-U6')) for t in lhs[i::2]),[])
 with cf.ThreadPoolExecutor(2)as th:out=sum(th.map(lane,range(2)),[])
 write(tables/'post_extra_points.csv',out)
 rate.windows={z['case']:z for z in lhs};rate.source0=idx(get('check_capture'),'case');rate.wds=['extra']
 refs=[x for x in plans if x['short'] in ('A','B','C','N1-C','Six-C','Full-C','T9','N1-T9','Six-T9','Full-T9')]
 rate.calculate(get('post_extra_points')+[q for q in get('check_points')if q['short']in {r['short']for r in refs}],new+refs,[],'ext_')
if __name__=='__main__':go();positions()
