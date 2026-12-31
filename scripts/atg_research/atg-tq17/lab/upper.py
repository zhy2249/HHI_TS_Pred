from short import *
def proof(i):
 r=[]
 g=read(data/'inputs_q.csv')[i]
 for pool in ['four','many']:
  v,z,O,st,n,Q,word,t=qdata(i,pool)
  best=np.minimum.reduceat(Q,st);m=Q-best[O];s=v[:,13];first=v[:,1]==0
  rank=np.argsort(np.rec.fromarrays([O,Q],names=['u','c']),order=['u','c'])
  firstix=rank[st]
  vals=np.full((len(n),4),1e9);np.minimum.at(vals,(O,par(word)+2*par(word>>1)),m)
  C=np.full((len(n),4),1e9)
  for a in range(4):
   good=n>a;C[good,a]=m[rank[st[good]+a]]
  Q4=np.sort(np.r_[C.T,C.T+2,C.T+3,C.T+3].T)[:,:4]
  rule1=np.maximum(0,1-C[:,1]/2);rule2=2-Q4.mean(1)
  k=z[firstix,4]
  de=100/int(g['totalBits'])
  for threshold in [0,7,12,16,24,32]:
   for frame,sel in [('all',k>=threshold),('first',(k>=threshold)&first)]:
    w=s*sel
    pc=lambda x:de*(w@x)
    R=np.sort(vals)[:,1]
    r.append(dict(i=i,pool=pool,threshold=threshold,frame=frame,mass=w.sum(),free=de*2*w.sum(),one=pc(rule1),two=pc(rule2),near1=pc(C[:,1]<1),near2=pc(C[:,1]<2),same=pc((C[:,1]<2)&(R>2)),exit1=pc(np.maximum(0,1-R/2)),movable=pc((C[:,1]<1)&~first)))
 return r
if __name__=='__main__':
 z=sum(map(proof,range(6)),[]);write('fair',z)
 for r in ['four','many']:
  for k in [0,7,12,16]:
   v=[t for t in z if t['pool']==r and t['threshold']==k and t['frame']=='all']
   print(r,k,np.round([np.mean([x[h] for x in v])for h in 'mass free one two near1 near2 same exit1'.split()],5))
