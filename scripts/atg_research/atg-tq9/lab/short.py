from base import *
import collections
from concurrent.futures import ProcessPoolExecutor
def collect(i):
 k=rows[i]['case'];d=P(os.environ['Q']);p=d/'anchors'/k/'region.bin';ref=read(B/'inputs_q.csv')[i]
 assert ref['case']==k and sha(p)==ref['sha_region']
 v=np.fromfile(p,'<i4');j=0;labels=[];xyz=[]
 while j<len(v):
  h=v[j:j+16];j+=16;n=h[3]*h[4];r=v[j:j+7*n].reshape(n,7);j+=7*n
  assert np.array_equal(np.sort(r[:,6]),np.arange(n))
  labels.append(h.copy());xyz.append(r[r[:,6],3:6])
 z=np.vstack(xyz);h=np.stack(labels)
 x,o,l,w,s,sh,fr,I,ty,n=inp(i)
 parts=np.repeat(np.arange(len(n)),n);j=np.arange(len(z))-(np.cumsum(n)-n)[parts]
 keep=j<=l[parts];assert np.array_equal(z[keep,0],o)and np.array_equal(z[keep,2],x)
 assert np.all(z[~keep,:2]==0)
 path=d/('m1'if i<4 else'validation')/k
 assert sha(path/'paths.csv')==json.loads((path/'receipt.json').read_text())['table']
 md=d/'materials'/'detail'/k;au=read(md/'audit.csv')
 assert sha(md/'audit.csv')==ref['sha_audit'] and sha(md/'prices.npz')==ref['sha_prices']
 prices=np.load(md/'prices.npz',allow_pickle=False)['price'].T
 vis={int(q['visit']):q for q in au};choice=[];c0=0
 with open(path/'paths.csv')as f:
  next(f)
  for visit,g in it.groupby(f,key=lambda q:int(q.split(',',1)[0])):
   if visit not in vis:continue
   t=vis[visit]; idx=int(t['id']);lam=float(t['lam']);wt=float(t['weight']);base=int(t['offset'])
   assert np.isclose(w[idx],n[idx]/1024/lam)
   used=set();c0+=1
   for j,sr in enumerate(g):
    a=sr.strip().split(',');p0=prices[base+j]
    if int(a[2])>3 or int(a[18])!=1 or int(a[17])!=1 or int(a[16])!=h[idx,7]-1 or int(a[15])!=l[idx]:continue
    xj=int(a[19]);assert 0<=xj<l[idx] and xj==int(a[20]) and int(a[1])==idx
    assert np.array_equal([int(a[q])for q in [2,15,16,17,18,23,24]],p0[[0,5,6,7,8,10,11]])
    if xj in used:continue
    used.add(xj)
    choice.append([idx,xj,visit,wt,(p0[10]-prices[base,10])/lam,(p0[11]-prices[base,11])/32768])
   assert j+1==int(t['cand'])
 assert c0==len(vis)
 np.savez_compressed(B/f's{i}.npz',t=h,z=z,loss=np.array(choice))
 print(k,len(choice),flush=True)
if __name__=='__main__':
 with ProcessPoolExecutor(3)as f:list(f.map(collect,range(6)))
