from report import *
def create():
 for i in range(6):
  k=rows[i]['case'];q=P(os.environ['Q']);src=q/('m1'if i<4 else'validation')/k
  assert sha(src/'visits.csv')==json.loads((src/'receipt.json').read_text())['visits']
  vs={r['visit']:r for r in read(src/'visits.csv')}
  au=read(q/'materials'/'detail'/k/'audit.csv')
  v=np.array([[int(t[x])for x in ['visit','id','sourceDiff','nEdges','bif','originalEnd'] ]for t in [vs[a['visit']]for a in au]])
  assert np.array_equal(v[:,1],[int(t['id'])for t in au])
  np.save(B/f'v{i}.npy',v)
def audit():
 out=[]
 for i in range(6):
  b=Batch(i);k=rows[i]['case'];v=np.load(B/f'v{i}.npy');p=np.load(B/f'p{i}.npz')['h'];a=p[:,0].astype(int)
  assert np.array_equal(v[:,1],a)
  w=p[:,1];dif=v[:,2];wt=np.bincount(a,w*(dif==0),minlength=len(b.l));pos=np.bincount(a,w*(dif>0),minlength=len(b.l))
  assert np.allclose(wt+pos,1)
  d=(b.solve(style=1,rate='occ')[:,0]-b.solve(**MAIN,rate='occ')[:,0])*100/b.B
  f=np.load(B/f's{i}.npz');t=f['t'];kept=t[:,12]==0
  slots=np.bincount(a,w*dif,minlength=len(b.l))
  for g,M in [('all',np.ones(len(b.l),bool)),('first',b.p==0),('rest',b.p>0),('inter',b.I==0),('intra',b.I>0)]:
   out.append(dict(i=i,scope=g,tu=int(M.sum()),entries=int(M[a].sum()),mismatches=int((M[a]&(dif>0)).sum()),onlySame=int((M&(pos==0)).sum()),onlyDifferent=int((M&(wt==0)).sum()),sameWeight=float(np.sum(M*wt)),sameSource=float(d@(wt*M)),differentSource=float(d@(pos*M)),cellDiff=float(np.sum(slots*M)),cellTotal=int(b.n@M),at4=float(np.sum(w*M[a]*p[:,10:17:2].max(1))*100/b.B),at8=float(np.sum(w*M[a]*p[:,10::2].max(1))*100/b.B)))
 write('matched',out)
 print([q for q in out if q['scope']=='all'])
if __name__=='__main__':
 import sys
 if 'copy'in sys.argv:create()
 audit()
