import lattice7 as latlib
from cell7 import *
from pair7 import pair
from cost7 import post
def fitbanks():
 src=combine([data(k)for k in learn])
 ds={}
 for name in ['ISXW','ISAG','ISLDW','IS','IW','ISW','IA','ISWJ','ISDQ','ISQ']:
    u=fit(src,name,.20)
    u[np.arange(len(u))//8%2==1]=0
    for r in [.33,.67,1.]:
        ds[name+'_'+str(round(100*r))]=np.rint(u*r).astype('i4')
 np.savez('banks.npz',**ds)
def run(k):
 z=latlib.exact(k,bank='banks.npz');rows=pair(k,z)
 print(k,*[round(row['eq'],4)for row in rows[::3]],flush=True)
 return rows
if __name__=='__main__':
 if 'fit'in sys.argv:fitbanks()
 if 'dev'in sys.argv:
    with cf.ProcessPoolExecutor(3)as pool:t=list(pool.map(run,dev7))
    write('banks_dev.csv',sum(t,[]))
    for z in sorted(zip(*t),key=lambda r:-sum(q['eq']for q in r))[:8]:
        print(z[0]['version'],np.round([np.mean([x['eq']for x in z]),np.mean([x['post']for x in z])]+[x['eq']for x in z],4))
