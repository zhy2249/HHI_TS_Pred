from base import *
def fore(i):
 z=np.load(cache/f'ep{i}.npy')
 ii,j,h,m,s,k,v,L,d,f=z.T
 g=v>>k;t=point(i)
 a=1+2*np.floor(np.log2(g+1))+k
 b=1+2*np.floor(np.log2(1+(g//2)))+k+1
 c=1+2*np.floor(np.log2(1+(g//4)))+k+2
 Q=length(v,k)
 assert (L==Q).all()
 out=[]
 for name,sel in [('all',ii>=0),('second',h==1),('bypass',h==0),('dc',j==0),('HDC',(h==1)&(j==0)),('HAC',(h==1)&(j!=0)),('occ',(h==0)&(j>0)),('g0',k==0)]:
  def gain(q):return rate(i,(L[sel]-q[sel]).sum())
  out.append(dict(i=i,tag=name,n=sel.sum(),base=rate(i,L[sel].sum()),g0=gain(a),g1=gain(b),g2=gain(c),oracle=gain(np.minimum.reduce([L,a,b,c])),**{f'q{r}':int(sum(sel&(g.clip(0,9)==r)))for r in range(10)}))
 return out
def avg(r,k):return np.mean([float(u[k])for u in r])
if __name__=='__main__':
 z=sum(map(fore,ids('learn','select')),[])
 write('pilot',z)
 for name in ('learn','select'):
  for tag in dict.fromkeys(t['tag']for t in z):
   y=[q for q in z if q['tag']==tag and q['i']in ids(name)]
   print(name,tag,np.round([avg(y,k)for k in ['base','g0','g1','g2','oracle']],4),np.sum([[q[f'q{t}']for t in range(10)]for q in y],0))
