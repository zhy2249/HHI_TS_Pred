from common import *
from concurrent.futures import ThreadPoolExecutor
def one(r):
 k='%03d'%int(r['i']);f=d5/'bvi'/k/'sample.rich'
 assert sha(f)==r['rich']and sha(f.with_suffix('.extra'))==r['extra']
 z=wk/'bits'/(k+'.a4');w=z.with_suffix('.tmp')
 if z.exists() and z.stat().st_size==2*(int(r['regular'])+int(r['ep'])):return
 subprocess.run([wk/'a4rows',f,w],cwd=d5,check=True)
 assert w.stat().st_size==2*(int(r['regular'])+int(r['ep']))
 w.replace(z)
 for path in [f,f.with_suffix('.extra')]:
  with path.open('rb')as h:os.posix_fadvise(h.fileno(),0,0,os.POSIX_FADV_DONTNEED)
 print(k,flush=True)
if __name__=='__main__':
 subprocess.run(['g++','-DWIDTH=48','-std=c++17','-ffast-math','-O3','-march=native','-I'+str(lab),'-I'+str(d5/'speed/build'),srcdir/'prior.cpp',d5/'speed/build/predict.o','-o',wk/'a4rows'],check=True)
 with ThreadPoolExecutor(2)as pool:list(pool.map(one,[x for x in co.values() if x['part']=='check']))
