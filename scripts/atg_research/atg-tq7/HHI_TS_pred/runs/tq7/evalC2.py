from light7 import *
from cost7 import pair,post
import slope7,lattice7
def one(k):
 d=cd(k)
 if not (d/'slopes.npy').exists():slope7.run(k)
 steps=lattice7.exact(k,names=['ISAG_67'],bank='banks.npz')
 dset=pair(k,steps);p=post(k,steps)
 for q in dset:q.update(p[q['version']])
 rec=dset[0];save(d/'c2.json',rec)
 print(k,round(rec['eq'],5),round(rec['postFixed'],5),flush=True)
 return rec
if __name__=='__main__':
 keys=eval7
 with cf.ProcessPoolExecutor(3)as pool:rows=list(pool.map(one,keys))
 write('proxyC2.csv',rows)
