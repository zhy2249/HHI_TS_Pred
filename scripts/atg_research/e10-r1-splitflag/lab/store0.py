from play import *
pilots=['LB_BQMall_s64_f32_q27','RA_Johnny_s64_n33_q27']
def prepare():
 points=idx(get('points'),'case','short');sub=[t for t in plans if t['short'].endswith('-T9') or t['short'] in ('T9-A','T9-C','T7-A','T7-B','T7-C','T7-BC','T7-AB','T7-AC')]
 sm=meta/'pilot.list';emit([arm(65535,'Current',set())]+sub,sm)
 def lane(i):
  for k in list(windows)[i::2]:
   if k in pilots:
    r=play(k,2*i,plans,'copy',meta/'final.list',lambda q:True)
   else:r=play(k,2*i,sub,'pilot',sm,lambda q:True)
   for a in r:assert a['digest']==points[k,a['short']]['digest']
 with cf.ThreadPoolExecutor(2)as th:list(th.map(lane,range(2)))
if __name__=='__main__':prepare()
