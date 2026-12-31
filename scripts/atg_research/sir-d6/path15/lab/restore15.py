from compact15 import *
from export15 import choices,material
import tempfile
def main():
 # Pure reconstruction from aggregated BVI training statistics. Work under temporary roots to prevent any overwrites.
 import basis15 as b,join15 as j,precision15 as pr,compact15 as cp,export15 as ep
 assert sha(pub15/'frozen.json')=='adeab982e213117ee83b5a863bf7c7b3a848f3202d1d5a02fdbe1ed9113df31c'
 assert sha(work15/'moments.npz')=='66d522f5cb752398ebe06f194c237f5216d61bc90d59bcd5ea820930bbf3e674'
 expected={x['label']:x for x in tab15('layout')}
 M,V,n=data()
 with tempfile.TemporaryDirectory(dir=work15)as loc:
  folder=Path(loc)
  for module in (j,pr,cp,ep):module.work15=folder
  for module in (j,pr):module.save15=lambda *a,**k:None
  j.fit(M,'J',5,(512,));j.fit(M,'K',5,(384,))
  pr.input15(V);pr.reduce15(M,'K384')
  for name,(key,k,f,identity)in choices.items():
   r,c=bundles[key];w=np.fromfile(folder/(r+'.dat'),dtype='u1');x=np.fromfile(folder/(c+'.dat'),dtype='u1')
   w[:768]=x[:768];w[1528:1528+16*1536]=x[1528:1528+16*1536]
   dump(folder/(key+'.dat'),w.tobytes())
   cp.train15(key,'cover',0,256,4,True)
   d=ep.material(name)
   assert {s:str(v)for s,v in d.items()}==expected[name]
   dest=work15/(name+'.dat')
   if dest.exists():assert sha(dest)==d['digest']
   else:dump(dest,(folder/(name+'.dat')).read_bytes())
   print('recomputed',name,d['digest'])
if __name__=='__main__':main()
