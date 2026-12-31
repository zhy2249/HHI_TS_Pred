from native7 import *
from validate7 import checkworld
from fees import fees,run
import traceback
def trial(j):
 k=feedback4.cases()[j]
 if not (oracle7.O/'shadow'/k/'check.dat').exists():return checkworld(k)
 run(k,'shadow')
 return fees(k,'shadow')
def action(i):
 try:
    if i<8:return run7(feedback4.cases()[i])
    if i==16:return run7(dev[1],'off')
    return trial(i-8)
 except Exception:
    traceback.print_exc();return None
if __name__=='__main__':
 order=[0,1,2,3,4,5,6,7,14,15,16,10,11,8,9,12,13] if len(sys.argv)==1 else list(map(int,sys.argv[1:]))
 with cf.ThreadPoolExecutor(11)as pool:res=dict(zip(order,pool.map(action,order)))
 assert all(res.values())
 if len(res)==17:
    write('pricelist.csv',sum([res[j] for j in range(8,16)],[]))
    write('native.csv',[res[j]for j in range(8)])
