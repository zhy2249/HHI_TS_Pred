from lock import signature
from batch import *
def collect():
 signature()
 items=[z for z in load('cohort') if z['part']=='check']
 assert len(items)==35 and len(set(z['seq']for z in items))==6
 done=[]
 with cf.ThreadPoolExecutor(2)as pool:
  for r in pool.map(one,items):
   done.append(r);print(len(done),r['i'],r['n'],flush=True)
 save('aux_check',done)
 print('verified',len(done),*[sum(x[h]for x in done)for h in ['frames','n','ep_no_site','reg_no_site']])
if __name__=='__main__':collect()
