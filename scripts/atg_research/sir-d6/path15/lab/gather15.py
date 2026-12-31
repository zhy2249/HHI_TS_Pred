from readfit15 import *
def network():
 tasks=[]
 for t in ['J256_0','J512_0','J256_8']:
  for k in ['blend','later','marginal','full','shared']:
   tasks.append((t,k,255,256))
  if t=='J512_0':tasks+=[(t,'signal',255,256),(t,'later',127,256),(t,'later',255,1024),(t,'later',511,256)]
 serialize(tasks,'z')
 q=tab15('spec_z')
 run(q,'mixed');score(q,'mixed')
if __name__=='__main__':network()
