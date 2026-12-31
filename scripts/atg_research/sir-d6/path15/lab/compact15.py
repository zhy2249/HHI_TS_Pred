from merge15 import *
from project15 import matrix,solve,columns
columns.update(cover=[*range(32,40),*range(8,16),*range(16,32)],physical=[*range(32,40),*range(16,32)])
def discrete(x,m,g,bits=8,rounds=2):
 levels=np.array([355./(2**24)*(1<<j)for j in range(3,14)])
 q=127 if bits==8 else 7
 val=np.full(len(x),np.inf);code=np.zeros_like(x,dtype='i1');ep=np.zeros(len(x),dtype='u1')
 for j,z in enumerate(levels):
  w=np.clip(np.rint(x/z),-q,q)
  u=w*z;a=np.einsum('nij,nj->ni',m,u)-g
  for step in range(rounds):
   for l in (range(x.shape[1]) if step%2==0 else reversed(range(x.shape[1]))):
    d=np.clip(w[:,l]-np.rint(a[:,l]/(z*m[:,l,l])),-q,q)-w[:,l]
    w[:,l]+=d;u[:,l]+=d*z;a+=m[:,l,:]*(z*d)[:,None]
  cost=np.einsum('ni,ni->n',u,a-g)
  use=cost<val;val[use]=cost[use];ep[use]=j;code[use]=w[use].astype('i1')
 return code,ep+3,levels[ep][:,None]*code
def train15(key,name,k=127,reg=256,bits=8,same=False):
 base=key+'_0';g,H,f=matrix(base,'train')
 x,M,r=solve(g,H,columns[name],reg)
 metric=Metric(x,M)
 if same:
  basis,label=dec(bundles[key][0]);k=len(basis)
  a,b=metric.aggregate(label,k)
  w,h,p=discrete(np.linalg.solve(a,b[:,:,None])[:,:,0],a,b,bits)
  z=label.astype(int)+1
  initial=0.
 else:
  seed=metric.plant(k);w,h,p=discrete(x[seed],M[seed],r[seed],bits)
  initial=metric.table(p).min(axis=1).sum()
  for j in range(6):
   z=metric.table(p).argmin(axis=1)
   a,b=metric.aggregate(z,k)
   u,s,v=discrete(np.linalg.solve(a,b[:,:,None])[:,:,0],a,b,bits,1)
   better=quad(a,v-p)+2*np.einsum('ki,ki->k',np.einsum('kij,kj->ki',a,p)-b,v-p)<0
   w[better]=u[better];h[better]=s[better];p[better]=v[better]
  z=metric.table(p).argmin(axis=1)+1
  z[f==0]=0
 w=np.vstack([np.zeros((1,w.shape[1]),dtype='i1'),w])
 h=np.r_[np.array([3],dtype='u1'),h]
 loss=quad(M,w[z]*((355./2**24)*(1<<h[z].astype('i')))[:,None]-x).sum()
 tag=base+'_'+name+('_t'if same else '_p')+str(bits)+'_'+str(k)+'_'+str(reg)
 y=z.astype('u1'if k<256 else '<u2')
 dump(work15/(tag+'.head'),y.tobytes()+h.tobytes()+w.tobytes())
 return dict(tag=tag,model=base,key=name,k=k,ridge=reg,tied=int(same),bits=bits,width=x.shape[1],bytes=(k if same else k+1)*(1+x.shape[1]*bits//8),loss=loss,first=initial,sig=sha(work15/(tag+'.head')))
def trainall(key):
 rows=[]
 for name in ['blend','physical','cover','shared']:
  for bits in ([8,4]if name=='cover'else [8]):
   rows.append(train15(key,name,127,256,bits))
  if name in ['cover','blend']:rows.append(train15(key,name,0,256,4,True))
 save15('all_'+key,rows)
 print(key,[(v['key'],v['bits'],v['tied'],round(v['loss']))for v in rows],flush=True)
if __name__=='__main__':
 for key in sys.argv[1:]:trainall(key)
