from quant23 import *
def trace(idx,mode):
 assert idx in (3,12,14,15)
 p=work23/f'gradient_{idx}_{mode}.f32'
 z=np.fromfile(p,'<f4').reshape(-1,2640)
 return z
def pool():
 bank=[];names=[]
 _,m=initw()
 for idx,mode in [(14,0),(15,1),(14,3),(3,0),(12,0)]:
  z=trace(idx,mode)
  assert len(z)==7
  for it in (0,1,3,6):
   aux=z[it].copy()
   key=len(names);c=make(aux,m[idx])
   if mode==3:
    # evaluate this model separately with one pole at 1/256
    assert not np.any(aux[:47*48].reshape(47,3,16)[:,2])
   names.append(dict(id=key,basis=idx,mode=mode,epoch=it,name=f'{idx}-{mode}-{it}',sha=hashlib.sha256(c).hexdigest()))
   bank.append(c)
 save23('sweep',names)
 write('sweep',bank)
def small():
 z=trace(15,1)
 assert len(z)==7
 _,m=initw();bank=[];meta=[]
 for ix in (1,3,6):
  a=z[ix];b=a[47*48:].astype(float)
  for k in (0,1,2,4,8):
   aux=a.copy();aux[47*48:]=0 if k==0 else np.clip(np.rint(b/(k*256*U0)),-8,7)*k*256*U0
   bank.append(make(aux,m[15]));meta.append(dict(id=len(meta),epoch=ix,step=k,clipped=int((np.abs(b)>7*k*256*U0).sum())))
 write('dc',bank);save23('dc_codes',meta)
def prep():
 s=(lab23/'screen23.cpp').read_text().replace('else if(string(argv[3])=="slow")','else if(string(argv[3])=="one")evaluate<4,1>(prefix,part);\n else if(string(argv[3])=="slow")')
 assert 'evaluate<4,1>'in s
 put(lab23/'trial23.cpp',s)
if __name__=='__main__':
 for cmd in sys.argv[1:]:globals()[cmd]()
