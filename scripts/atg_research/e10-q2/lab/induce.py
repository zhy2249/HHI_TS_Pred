from capture import *
def manifest():
 b=get('inputs');assert len(b)==137
 for f in groups:
  ns=np.array([list(map(int,r[f'count{f}'].split()))for r in b]);ks=np.array([list(map(int,r[f'kept{f}'].split()))for r in b]);log(f,ns.sum(axis=0),ks.sum(axis=0))
  plan=[]
  for r in b:
   key=r['case'];arg=[key,int(r['role']=='bvi_check'),int(r['cfg']=='RA')]
   for u,v in zip(r[f'count{f}'].split(),r[f'kept{f}'].split()):arg+=[u,v]
   plan.append(' '.join(map(str,arg)))
  put(meta/f'bvi{f}.list','\n'.join(plan)+'\n')
 log(cc.Counter(r['role']for r in b))
def grow(f,mode,pin):
 logs=root/'logs';k=f'g{f}_{mode}';out=meta/(k+'.txt')
 count=12 if f==2 else 20
 stride=12 if f==2 else 7
 smooth=[18,18,22,5][mode]
 r=run([root/'bin/grow',root/'raw',f,width[f],len(inputs(f)),stride,count,mode,smooth,out],root,'grow_'+k,pin)
 assert len(out.read_text().splitlines())==count
 q=dict(f=f,method=mode,subsample=stride,n=count,smooth=smooth,sha=sha(out),**r)
 log(k,r['cpu'],r['kib']);return q
def go():
 manifest()
 def lane(f):
  return [grow(f,t,6 if f==2 else 8)for t in [0,1,3,2]]
 with cf.ThreadPoolExecutor(2)as pool:out=sum(pool.map(lane,groups),[])
 write(tables/'growth.csv',out)
if __name__=='__main__':go()
