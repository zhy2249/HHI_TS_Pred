from metrics import *
import numpy as np
sources='ctx self area mode displacement forecast certainty preference sender surprise tail phase shape region skip'.split()+[f'N{i+1}_error'for i in range(9)]+[f'N{i+1}_confidence'for i in range(9)]
assert len(sources)==33
def select(G,H,use,k,prior):
 # Regularized forward selection with a Schur update in the unselected span.
 A=H.copy();v=G.copy();ids=[]
 for j in range(k):
  score=v*v/np.maximum(A.diagonal(),1e-7)
  score[~use]=-1;score[ids]=-1
  top=int(score.argmax())
  if score[top]<.6:break
  u=A[:,top].copy();c=A[top,top];v-=u*(v[top]/c);A-=np.outer(u,u/c);ids.append(top)
 code=[]
 if ids:
  B=H[np.ix_(ids,ids)];val=np.linalg.solve(B,G[ids])
  # Convert log-odds per unit of prefix score to 1/256 of the 567 correction tick.
  v=np.clip(np.rint(val*256*16/np.log(2)),-1023,1023).astype(int)
  code=[(i,int(w))for i,w in zip(ids,v)if w]
 return code
def matrices(file0):
 a=np.fromfile(meta/file0,dtype='<f8').reshape(4,37,-1)
 return a[:,:,0],a[:,:,1:100],a[:,:,100:].reshape(4,37,99,99)
def make(names,filename,mat):
 h,g,G=matrices(mat)
 sum0=[]
 f=[]
 for fold in [0,1,2,3,9]:
  cut=np.arange(4)!=fold;Y=g[cut].sum(axis=0);U=G[cut].sum(axis=0);tot=h[cut].sum(axis=0)
  for n,mode,which,k,lamb in names:
   for j,t0 in enumerate(targets):
    t=int(t0['unit'][1:])-1
    allow=[]
    for i in range(99):
     a=i//3;v=i%3
     ok= (mode=='J'or mode=='N'and a>=15 or mode=='X'and (a<=14 or 15<=a<24) or mode=='L' and (a<13) or mode=='G' and (a<15 or a-15==t or a-24==t))
     if a in [8,9,10]and mode in ['G','L']:ok=False
     if which==1 and v==0:ok=False
     if which==2 and v!=1:ok=False
     allow.append(ok)
    H=U[j];reg=H+np.diag(.012*H.diagonal()+lamb+tot[j]*.0006)
    terms=select(Y[j],reg,np.array(allow),k,lamb)
    f.append(' '.join(map(str,[fold,n,j,len(terms),*[x for y in terms for x in y]])))
    for i,w in terms:sum0.append(dict(fold=fold,model=n,id=j,target=t0['key'],feature=i,source=sources[i//3],exp=[3,7,11][i%3],w=w))
 write(models/(filename+'.kernel'),'\n'.join(f)+'\n')
 save(filename+'_design',sum0)
if __name__=='__main__':
 names=[(f'{m}{k}',m,0,k,300)for m,k in [('G',4),('L',4),('X',4),('J',1),('J',2),('J',4),('J',8),('J',16),('N',4)]]+[('J4s','J',0,4,4000),('J4m','J',1,4,500),('J4h','J',2,4,400)]
 make(names,sys.argv[1],sys.argv[2])

