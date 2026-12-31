from bench import *
import hybrid,proxy,gates
B=(4,12,1,0,0)
def one(i):
 if not (cache/f'design{i}_first_G2.npz').exists():gates.build(i)
 s=[];sim=[];other=[]
 for p in ['D','B','P4','P8','B2','A','G2','G4','G2p']:
  s+=run(i,'first',p,[B],show=p=='B')
 for p in ['D','B']:
  s+=run(i,'last',p,[B])
  s+=run(i,'first',p,[(4,w,a,b,t)for w,a,b,t in
   [(12,0,0,0),(10,1,0,0),(8,1,0,0),(6,1,0,0),(4,1,0,0),(1,1,0,0),
    (12,1,32,0),(12,1,64,0),(12,1,128,0),(12,1,256,0),(10,1,128,0),
    (12,1,0,32),(12,1,0,64),(12,1,0,128),(12,1,0,256),(12,1,0,512)]])
 for k in [-1,*range(1,9)]:
  sim+=run(i,'first','B',[B],trial=k)
 H=[B,(4,10,1,128,0),(5,8,1,64,0),(6,6,0,0,128)]
 other+=hybrid.hybrid(i,'first',H,[-1,1,2,4,8])
 other+=proxy.score(i,'first',[*H,(4,10,0,0,0),(4,12,0,0,0)])
 return summarize(s),summarize(s,True),summarize(sim),other
if __name__=='__main__':
 with ProcessPoolExecutor(3)as ex:q=list(ex.map(one,range(6)))
 for k,v in zip(['test','frames','stability','budget'],zip(*q)):write(k,sum(v,[]))
 for m in [0,3]:
  for t in zip(*[r[m]for r in q]):
   a=t[0]
   if a['N']!=4 or a['W']!=12 or a['window']:continue
   s=np.array([x['savePct']for x in t])
   print(a['pool'],a['pick'],a['KL'],a['beam'],s.round(5),round(s[:4].mean(),5),round(s[-2:].mean(),5),round(s.mean(),5))
