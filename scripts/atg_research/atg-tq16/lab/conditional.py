from capacity import *
from variants import rawtable
# Coupled old and new menu evaluated under the very same candidate sets; no independence assumption.
def test_i(i):
 tag='cold10_5'
 r=baseline(i,1)
 alternative=bank(i,1,tag)
 pos=0
 arr=[]
 for s,tab,univ in rawtable(i,1):
  a=s[0];n=len(a);sl=slice(pos,pos+n);pos+=n
  t=a[:,7]-5;pair=s[8]
  good=(t[:,None]<0)|(tab[:,t].T==pair[:,None])
  alt=alternative[sl]
  # For every slot, test replacing exactly one of its four terminal-row entries.
  # Keep other slots unchanged. The replacement has the same explicit index semantics/cost tier.
  lo=np.full((6,4,n),1e9);hi=-lo.copy();ref=np.zeros((6,4,n,5));matched=r['meta'][sl,17].astype(int)
  tagD=r['d'][sl,:5].copy()
  coeff=np.arange(4)
  cache0={}
  for ti,st in enumerate(tab):
   h=good[:,ti];ix=np.flatnonzero(h)
   if not len(ix):continue
   vlist=[]
   for j,z in enumerate(st):
    if (j,z)not in cache0:
     x=univ[z].astype('f8');cache0[j,z]=vectors(x,chargeflag(a,x,1,j),j)[:,:,:5]
    vlist.append(cache0[j,z][ix])
   # candidate indices (slot,terminal) and DCT fallback
   panel=np.concatenate(vlist+[tagD[ix,None]],axis=1)
   jj=np.arange(len(ix));idx=panel[:,:,0].argmin(1);old=panel[jj,idx]
   panel[jj,idx,0]=1.e25
   sec=panel[jj,panel[:,:,0].argmin(1)]
   test=alt[ix,:,:,:5].reshape(len(ix),24,5)
   after=np.where((idx[:,None]==np.arange(24)[None,:])[:,:,None],sec[:,None,:],old[:,None,:])
   val=(old[:,None,:]-np.where((test[:,:,0]<after[:,:,0])[:,:,None],test,after)).reshape(len(ix),6,4,5)
   gain=val[:,:,:,0].transpose(1,2,0)
   lo[:,:,ix]=np.minimum(lo[:,:,ix],gain);hi[:,:,ix]=np.maximum(hi[:,:,ix],gain)
   keep=matched[ix]==ti
   ref[:,:,ix[keep]]=val[keep].transpose(1,2,0,3)
  assert np.min(hi)>=-1.e6 and np.max(lo)<=1.e6
  assert np.all(ref[:,:,:,0]>=lo-1.e-6)and np.all(ref[:,:,:,0]<=hi+1.e-6)
  arr.append(np.concatenate([lo.sum(2)[:,:,None],hi.sum(2)[:,:,None],ref.sum(2)],2))
 net=pct(i,sum(arr))
 assert pos==len(r['meta'])
 return [dict(i=i,slot=k,s=j,lower=v[0],upper=v[1],guess=v[2],local=v[3],post=v[4],coef=v[5],alt=v[6])for k,t in enumerate(net)for j,v in enumerate(t)]
if __name__=='__main__':
 ii=ids() if 'all'in sys.argv else ids('learn')+ids('select')
 with ProcessPoolExecutor(6)as ex:z=sum(ex.map(test_i,ii),[])
 write('paired',z)
 r=average(z,'paired_mean',['slot','s'],list(z[0])[3:])
 for g in ['learn','select','LB8']:
  t=[x for x in r if x['split']==g]
  if not t:continue
  for k in ['lower','guess','upper']:
   u=max(t,key=lambda x:x[k]);print(g,k,u['slot'],u['s'],np.round([u[h]for h in ['lower','guess','upper','post','alt']],5))
