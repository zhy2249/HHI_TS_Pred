from base import *
def Q(i):
 return read(data/'inputs_q.csv')[i]
def visits(i):
 f=np.load(data/f'audit{i}.npz');m=f['meta'];p=f['pool'].T
 for r in m:
  o,n=map(int,r[10:12]);v=p[o:o+n]
  assert len(v)==n and np.sum(v[:,6]==0)==1
  cost=v[:,7]/r[12]+v[:,8]/32768
  yield r,v,cost
def reduces(g,y):
 x=np.full(np.max(g)+1,np.inf);np.minimum.at(x,g,y)
 return x[np.isfinite(x)]
def envelopes(d):
 d=np.sort(d-d.min())
 # Full fair source with 1,2,3,4 or 6 bits. Conditional binary suffix.
 c=np.arange(1,64)
 g=np.r_[0.,2+np.floor(np.log2(c))]
 # at most first 64 primary words, omit marginals strictly larger than k+1
 arr=d[:64];margins=np.sort((arr[arr<=7,None]+g).reshape(-1))[:64]
 assert len(margins)==64
 s=np.cumsum(margins);res={f'k{k}':max(0.,k-s[(1<<k)-1]/(1<<k))for k in (1,2,3,4,6)}
 z=np.exp2(-d).sum()
 res.update(cap=np.log2(z),cheap=int((d<2).sum()>1))
 assert max(res[f'k{k}']for k in (1,2,3,4,6))<=res['cap']+1e-7
 assert abs(res['k1']-(max(0,1-d[1]*.5) if len(d)>1 else 0))<1e-7
 return res
def compare(i):
 z=[];x=100/int(Q(i)['totalBits'])
 for r,v,c in visits(i):
  a=int(np.flatnonzero(v[:,6]==0)[0]);b=c.argmin()
  near=v[:,2];s=v[:,1];L=v[:,3];K=v[:,4]
  sample=dict(base=c[a]-c[b],records=len(c),first=r[1]==0,wt=r[-1],content=r[6],visible=L[b]==r[4] and v[b,-1]<r[4] and r[6])
  reduced=(v[:,0]==1)
  for tag,d in [('free',c),('ab',c[reduced]),('end',reduces(s,c)),('low',reduces(s%2,c)),('last',reduces(s+4*(K%2)+8*(L%2),c)),('held',c[s==s[b]])]:
   for label,val in envelopes(d).items():sample[tag+label]=val
  z.append(sample)
 def row(a,b):
  return dict(i=i,title=Q(i)['title'],qp=Q(i)['qp'],part=a,tu=sum(r['wt']for r in b),**{key:x*sum(t['wt']*t[key]for t in b)for key in z[0] if key not in ('wt','first','records')})
 ans=[row('all',z),row('first',[r for r in z if r['first']]),row('future',[r for r in z if not r['first']])]
 print(i,[round(ans[0][k],4)for k in ['base','content','visible','freek1','freek3','freecap','abcap','endcap','lowcap','lastcap','heldcap']],flush=True)
 return ans
if __name__=='__main__':
 with ProcessPoolExecutor(4)as ex:arr=list(ex.map(compare,range(6)))
 write('fair',sum(arr,[]))
