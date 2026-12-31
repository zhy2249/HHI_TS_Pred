from equal11 import *
if __name__=='__main__':
    while not(R/'V4/decoded.csv').exists():time.sleep(4)
    def work(j):return complete(['V2','V3','V4'][j], [8,10,6][j], 'CEC'[j],37)
    with futures.ThreadPoolExecutor(3)as p:v=list(p.map(work,range(3)))
    dump(R/'native/V_direct.csv',v);sync()
