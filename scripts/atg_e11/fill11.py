"""Fill the two QP32 positions in their predeclared test matrix, with the usual per-point lock."""
from closed11 import *
def one(v):
    t,core=v;z=next(x for x in selected('main','32')if x['title']=='FourPeople')
    folder=experiments/t/z['case']
    if (folder/'launch.json').exists():return
    try:item((t,1,z,core))
    except BlockingIOError:print(t,'already being encoded')
if __name__=='__main__':
    with futures.ThreadPoolExecutor(2)as pool:list(pool.map(one,[('R1',4),('Q2',6)]))
    sync()
