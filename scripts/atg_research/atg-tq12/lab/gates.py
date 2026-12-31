from bench import *
def build(i):
 # assess only opponents within a pre-existing DQ deficit in units of bits
 ep=np.load(data/f'epq{i}.npy');n=len(ep);bins=['G05','G1','G2','G4','G2p']
 out0={tag:np.full((n,3,16,4),1e30) for tag in bins}
 u={tag:np.zeros((n,4)) for tag in bins}
 seen=set()
 for r,v,c in visits(i):
  j=int(r[0])
  if j in seen:continue
  seen.add(j)
  h0=int(np.where(v[:,6]==0)[0][0]);assert v[h0,2]==0
  safe=(v[:,9]<r[4])&(r[6]==1);safe[h0]=True
  classes=np.where(v[:,4]<5,1,np.where(safe,2,0))
  h=v[:,1]+4*(v[:,4]%2)+8*(v[:,3]%2)
  for tag,budget in zip(bins,[.5,1,2,4,2]):
   ids0=np.flatnonzero((v[:,2]<=budget*32768)&((v[:,0]==1)|(tag=='G2p')))
   if tag=='G2p':
    ids0=np.r_[h0,[x for x in ids0[np.argsort(v[ids0,2],kind='stable')]if x!=h0][:4]].astype(int)
   base=ids0[c[ids0].argmin()]
   u[tag][j]=[c[h0]-c[base],len(ids0),c[h0]-min(c),base==h0]
   for b in ids0:
    for l in {0,classes[b]}:
     if out0[tag][j,l,h[b],0]>c[b]-c[base]:
      out0[tag][j,l,h[b]]=[c[b]-c[base],(v[b,7]-v[base,7])/r[12],(v[b,8]-v[base,8])/32768,int(b!=base)]
 for k in bins:np.savez(cache/f'design{i}_first_{k}.npz',grid=out0[k],info=u[k])
def check(i):
 build(i)
 a=[]
 for p in ['G05','G1','G2','G4','G2p']:
  a+=run(i,'first',p,[(n,w,1,b,s)for n,w,b in [(4,12,0),(4,10,128),(5,8,64),(6,6,0)]for s in (0,128)])
 return summarize(a)
if __name__=='__main__':
 with ProcessPoolExecutor(4)as ex:r=list(ex.map(check,range(4)))
 write('gates',sum(r,[]))
 for tag in ['G05','G1','G2','G4','G2p']:
  z=[[v for v in x if v['pool']==tag]for x in r]
  print(tag,np.mean([x[0]['visits']/x[0]['n']-1 for x in z]).round(4),np.mean([[y['savePct']for y in x]for x in z],axis=0).round(4))
