from base import *
V=P(os.environ['V']);D=P(os.environ['D']);Z=P(os.environ['Z'])
from bisect import bisect_left
def read_one(i):
 t=point(i);k=t['case'];p=D/'data'/k
 hdr=js(p/'start.json');assert sha(p/'sign.bin')==hdr['cost'] and hdr['hash']==t['data_sha']==sha(p/'tu.bin')
 sigs=np.fromfile(p/'sign.bin','<i4');a=np.fromfile(p/'tu.bin','<i4');tu,ac=old(i)
 mask=np.zeros(len(ac),'u1');u=0;tab={}
 while u<len(sigs):
  h=tuple(sigs[u:u+5]);n=sigs[u+5];assert h not in tab and 0<=n<=4
  tab[h]=sigs[u+6:u+6+n]
  u+=6+n+(1<<n)
 assert u==len(sigs)
 j=idx=0;cc=0
 while j<len(a):
  r=a[j:j+26];poc,x,y,w,h=map(int,r[:5]);n=w*h
  s=a[j+26:j+26+6*n].reshape(n,6);j+=26+6*n
  sp=tab.pop(tuple(r[:5]),[])
  if r[12]:continue
  assert np.array_equal(r[[0,3,4,6,7,8,11,15,16]],tu[idx,:9])
  cnt=tu[idx,-1];z=ac[cc:cc+cnt]
  xy=stencil(w,h)[0][z[:,0]]
  pos=xy[:,0]+xy[:,1]*w
  assert np.array_equal(s[pos,3],z[:,6]*((z[:,1]+1)//2))
  if len(sp):
   im={j0:cc+t0 for t0,j0 in enumerate(pos)}
   for o in sp:mask[im[o]]=1
  cc+=cnt;idx+=1
 assert cc==len(ac) and idx==len(tu) and not tab
 np.savez_compressed(data/f's{i}.npz',pred=np.packbits(mask))
 return dict(i=i,case=k,verifiedTU=idx,verifiedAC=cc,predicted=int(mask.sum()),raw=int(cc-mask.sum()),signFile=hdr['cost'])
def dual(i):
 m=point(i);base=next(r for r in read(V/'data/cases.csv')if r['case']==m['case']);i11=int(base['i'])
 assert base['sha256']==m['stream_sha']and base['bits']==m['whole_bits']
 tu,ac=old(i);M,st,own,pos,loc,valid,reg,imp=scan(tu,ac)
 with np.load(V/f'data/L{i11}.npz')as f:
  a={k:f[k]for k in ['edge','position','span','fr','m','state','n','x','y','step']}
 with np.load(V/f'data/P{i11}.npz')as f:wx=f['maxX'];hy=f['maxY']
 starts=np.where(a['edge']==2)[0];ends=np.r_[starts[1:],len(a['m'])]
 assert len(starts)==len(wx)
 keys={}
 for j,k in enumerate(zip(a['fr'][starts],a['span'][starts],wx,hy)):keys.setdefault(tuple(map(int,k)),[]).append(j)
 width={4:3,8:5,16:7,32:9};at=0;idx=[];cm=0;nc=0;tot=0
 beg=np.r_[0,np.cumsum(tu[:,3]+1)]
 for j,h in enumerate(tu):
  fr,w,b,L=map(int,h[:4]);v=keys[(fr,L+1,width[w],width[b])]
  z=np.flatnonzero(reg[beg[j]:beg[j+1]])[::-1]+beg[j];u=pos[z]
  for k in range(bisect_left(v,at),len(v)):
   l=v[k];g=slice(starts[l],ends[l])
   if not np.array_equal(u+1,a['position'][g]):continue
   if not np.array_equal(np.minimum(M[z],8),a['m'][g]):continue
   if not np.array_equal(st[z],a['state'][g]):continue
   if not np.array_equal(imp[z],a['edge'][g]!=0):continue
   coord=stencil(w,b)[0][u]
   assert np.array_equal(coord[:,0]+1,a['x'][g]) and np.array_equal(coord[:,1]+1,a['y'][g])
   idx.append(l);at=l+1;cm+=len(z);nc+=int(np.count_nonzero(M[z]));tot+=int(np.sum(a['n'][g]))
   break
  else:raise ValueError((i,j,w,b,L,at))
 assert cm==reg.sum()
 np.save(data/f'map{i}.npy',np.array(idx,'i4'))
 return dict(i=i,cross=i11,tu=len(idx),alltu=len(starts),positions=cm,events=tot,nz=nc)
if __name__=='__main__':
 with ProcessPoolExecutor(3)as ex:
  write('signs',list(ex.map(read_one,ids())),data)
  write('aligned',list(ex.map(dual,[i for i in ids()if point(i)['cfg']=='LB'])),data)
