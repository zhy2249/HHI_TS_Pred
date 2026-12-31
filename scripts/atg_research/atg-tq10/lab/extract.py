from core import *
from concurrent.futures import ProcessPoolExecutor
import zipfile,shutil
TT=P(os.environ['TT']);D=P(os.environ['D'])/'data'
tr=read(TT/'data/points.csv');inputs=read(TT/'data/sources.csv');sig=read(TT/'tables/slope_inputs.csv')
def one(i):
 k=tr[i]['case'];p=D/k;info=js(p/'start.json');meta=inputs[i]
 assert meta['case']==k==sig[i-6]['k']
 assert meta['data_sha']==info['hash']==sha(p/'tu.bin')
 assert info['bits']==int(tr[i]['whole_bits']) and info['stream']==meta['stream_sha']and info['reference']==meta['recon_sha']
 assert sha(p/'slope.bin')==sig[i-6]['slope_sha']==js(p/'slope.json')['sha']
 assert sha(p/'rdo.bin')==js(p/'rdo.json')['hash'] and js(p/'rdo.json')['rec']==info['reference']
 tv=np.fromfile(p/'tu.bin','<i4');sv=np.fromfile(p/'slope.bin','<i4')
 em=np.load(p/'rdo.npz',allow_pickle=False)['e']
 rv=np.fromfile(p/'rdo.bin','<i2');post=np.memmap(p/'post.i16','<i2',mode='r').reshape(info['n'],info['h'],info['w'])
 ph=sha(p/'post.i16');eh=js(p/'fields.json').get('err')
 if eh:assert eh==ph
 ix=j=r=u=0;tu=[];act=[];buf={};scanf=np.array(scan4());occ=set()
 while ix<len(tv):
  h=tv[ix:ix+26];fr,x,y,w,b=map(int,h[:5]);n=w*b
  q=tv[ix+26:ix+26+n*6].reshape(n,6);ix+=26+n*6
  if h[12]:continue
  st=sv[j:j+9];l=int(st[-1]);s=sv[j+9:j+9+l*10].reshape(l,10);j+=l*10+9
  assert np.array_equal(h[:5],st[:5]) and l and h[6]==s[0,1]
  assert np.array_equal(h[:5],rv[r:r+16].view('<i4')[:5])
  er=q[:,0]-q[:,1]-rv[r+16:r+16+n];r+=16+n
  assert np.array_equal(em[u:u+n],er);u+=n
  assert np.all(q[s[:,0],3]==(s[:,2]+s[:,3]%2)//2*s[:,9])
  assert np.all(np.abs(q[s[:,0],3])*2-s[:,3]%2==s[:,2])
  for yy in range(y,y+b,4):
   for xx in range(x,x+w,4):
    assert (fr,yy,xx)not in occ
    occ.add((fr,yy,xx))
  ind=len(tu);tu.append([fr,w,b,h[6],h[7],h[8],h[11],h[15],h[16],st[5],st[6],l])
  act.append(s[:,[1,2,3,4,5,6,9]])
  if not(h[11]or h[15]or h[16]):
   t=s[s[:,1]<16];assert np.array_equal(t[:,0],scanf[t[:,1],0]*w+scanf[t[:,1],1])
   buf.setdefault((w,b),[]).append((ind,er,post[fr,y:y+b,x:x+w].ravel(),q[:,0]-q[:,1]))
 assert ix==len(tv) and j==len(sv) and r==len(rv) and u==len(em)
 ht=np.array(tu,'i4');ac=np.vstack(act);idx=np.repeat(np.arange(len(tu)),ht[:,-1])
 archive=np.load(TT/'data'/f'a{i}.npz');assert np.array_equal(archive['tu'],ht)and np.array_equal(archive['signals'][:,:6],ac[:,:6])
 assert np.max(np.abs(ac))<=32767
 indices=[];vals=[]
 for (w,h),a in buf.items():
  indices.extend(t[0]for t in a)
  vals.append(np.stack([proj(np.stack([t[j] for t in a]),h,w)for j in (1,2,3)],axis=1))
 vals=np.concatenate(vals).astype('f4');indices=np.array(indices,'i4')
 assert np.all(np.sort(indices)==np.where((ht[:,[6,7,8]]==0).all(1))[0])
 loc=np.full(len(ht),-1);loc[indices]=np.arange(len(indices));bel=loc[idx]
 aa=(bel>=0)&(ac[:,0]<16)
 ep=vals[bel[aa],:2,ac[aa,0]];ea=ac[aa,4:6]*ac[aa,6:7]
 np.savez_compressed(data/f'v{i}.npz',tu=ht,ac=ac.astype('i2'),proj=vals,ids=indices)
 return dict(i=i,**dict(list(tr[i].items())[2:9]),tu=len(tu),positive=len(ac),ordinary=len(indices),check=len(ep),mae=np.abs(ep-ea).mean(),rms=np.sqrt(((ep-ea)**2).mean()),post_prior=int(eh!=None),post_sha=ph,rdo_sha=js(p/'rdo.json')['hash'],slope_sha=sig[i-6]['slope_sha'],**{k:v for k,v in meta.items() if k!='scope'})
if __name__=='__main__':
 z=TT/'TQ9-materials.zip'
 assert sha(z)=='7befc178d3a7de3827801dad574c005b89f93423e2a9f0c116f219278c004fcd'
 with zipfile.ZipFile(z)as f:
  for file in ['tables/slope_inputs.csv','data/points.csv','data/sources.csv']+['data/a%d.npz'%i for i in range(6,32)]:
   assert f.read('TQ9/'+file)==(TT/file).read_bytes()
 assert sha(TT/'data/exact.npy')=='2216584d35061b27f7f0305dbea513dd8d2fcf5213309b7b06ada4c64843670c'
 shutil.copy(TT/'data/exact.npy',data/'rate.npy')
 with ProcessPoolExecutor(4)as f:rows=list(f.map(one,range(6,32)))
 save('cases',rows,data)
 print([(k,sum(int(t[k])for t in rows))for k in ['tu','positive','ordinary','check','post_prior']])
