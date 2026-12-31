from verify6 import *
from eval6 import go,reportc
import bd6
extra=[11,115,119,123,127]
def refset():
 return [19,23,27,31,35]
def check_key(k):
 return (root/'supplement'/k/'31.json').exists()
if __name__=='__main__':
 assert len(read('timings'))==3216 and all(check_key(k)for k in hold)
 go('more',extra,hold)
 a,b,c=reportc('more',extra,hold)
 assert len(a)==80
 def lane(j):
  return [held(r,2*j)for r in a[j::4]]
 with cf.ThreadPoolExecutor(4)as ex:z=sum(ex.map(lane,range(4)),[])
 write(tables/'extra_decode.csv',z)
 write(tables/'extra_audit.csv',c)
 keep=[r for r in read('hold_points')if int(r['mode'])in [0,*refset()]]
 write(tables/'extra_points.csv',a+keep)
 bd6.results('extra_')
 log('extra hold passed',len(a))

