from fifteen import *
import numpy as np,math
N,K,D=1424,2182,80
def dump(f,v):
 with f.open('wb')as out:out.write(v);out.flush();os.fsync(out.fileno())
def readold():
 src=work10/'V8.dat'
 assert sha(src)==json.loads((pub13/'frozen.json').read_text())['files'][str(src.relative_to(root))]
 b=np.fromfile(src,dtype='u1')
 levels=np.array([0,2,4,8,16,32,64,128,192,224,240,248,252,254,255,0])
 code=b[50440:85352].reshape(K,16)
 alphabet=b[50424:50440].view('i1').astype(float)
 table=np.arange(240)
 alpha=levels[table>>4]
 bias=8*(1-alpha/256.)*alphabet[table&15]
 ax=np.arange(N)
 stop=((ax>=179)&(ax<401))|((ax>=445)&(ax<667))|((ax>=837)&(ax<1059))
 cmap=np.cumsum(np.stack((np.ones(N,int),1-stop),axis=1).reshape(-1)).reshape(N,2)-1
 assert cmap[-1,1]==K-1
 packed=b[1528:50424].view('i1').reshape(-1,16)
 exp=np.stack([b[:1528]&15,b[:1528]>>4],axis=1).reshape(-1)
 terms=packed.astype(float)*(1<<exp.astype(int))[:,None]
 read=terms[1536:2960];state=code[cmap].copy();state[stop,1]=0x87
 w=np.concatenate([read,bias[state[:,0]],alpha[state[:,0]],bias[state[:,1]],alpha[state[:,1]]],axis=1)
 return b,cmap,stop,state,terms,exp,alpha,bias,w
def extract():
 a=tab15('fitting')
 assert len(a)==len(set(x['i']for x in a))==77
 known={v['i']:v for v in tab12('verified_train')if v['label']=='Axis8'}
 for v in a:
  i=v['i'];q=co[i];u=known[i];assert q['part']=='train'and v['n']==u['n']and v['active']==u['active']and v['ep_direct']==u['raw']
 def load(k,d=float):return sum(np.fromfile(work15/('fit'+str(t)+'.'+k),dtype=d)for t in [0,1])
 M=load('M').reshape(-1,D,D)
 m=(np.triu(M)+np.triu(M,1).transpose(0,2,1))
 v=load('V').reshape(-1,16,16)
 V=np.triu(v)+np.triu(v,1).transpose(0,2,1)
 n=load('count','u8').reshape(-1,3)
 del M,v
 assert all(np.isfinite(r).all()for r in [m,V,n])
 assert n[:,0].sum()==sum(int(r['active'])for r in a)and np.max(abs(m[:,:16,:16]-V[1536:2960]))<1e-6
 b,cmap,stop,state,terms,exp,alpha,bias,w=readold()
 assert (n[stop,2]==0).all()
 res=[]
 for key,mask,weight in [('input',V[:1536],terms[:1536]),('read',m[:,:16,:16],w[:,:16]),('write',m[:,16:,16:],w[:,16:]),('joint',m,w)]:
  potential=np.einsum('ni,nij,nj->n',weight,mask,weight)
  assert potential.min()>=-1e-5
  rho=np.sort(potential)[::-1].cumsum()/potential.sum()
  r=dict(bank=key,n=len(rho),active=int((potential>0).sum()),mass=potential.sum(),k50=1+int(np.searchsorted(rho,.5)),k90=1+int(np.searchsorted(rho,.9)),k99=1+int(np.searchsorted(rho,.99)),k999=1+int(np.searchsorted(rho,.999)),p64=rho[63],p128=rho[127],p256=rho[255],p512=rho[511])
  res.append(r);print(r)
 save15('cover',res)
 with (work15/'moments.npz').open('wb') as f:np.savez_compressed(f,M=m,V=V,n=n);f.flush();os.fsync(f.fileno())
 print(sha(work15/'moments.npz'))
def data():
 z=np.load(work15/'moments.npz')
 return z['M'],z['V'],z['n']
if __name__=='__main__':extract()
