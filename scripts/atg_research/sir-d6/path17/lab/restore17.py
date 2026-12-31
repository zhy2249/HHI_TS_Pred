from seventeen import *
from tempfile import TemporaryDirectory
import engine17 as en,enable17 as ext,learn17 as learn
def restore():
 assert sha(pub17/'frozen.json')=='2b41b90fbd86f18d6aabe644fd3538fefe8a6be3217d3780d32d59b1ab505e14'
 with TemporaryDirectory(dir=work17)as tmp:
  out=Path(tmp)
  for kind in ['17a','19a']:
   m=kind[:-1];g,h,n=learn.readmom('train',kind)
   assert int(n.sum())==89401447
   x=en.np.array([learn.solve(g[t],h[t],.15,'total',2)[0]for t in range(49)])
   raw=en.np.fromfile(work17/('trial_'+kind+'.int'),dtype='<i2').reshape(-1,49,3,16)
   assert en.np.all(raw[16,:,0,:]==x)
   (out/('trial_'+kind+'.int')).write_bytes(raw.tobytes())
  for f in work17.glob('model_*_16_*.fp'):(out/f.name).write_bytes(f.read_bytes())
  en.work17=out;spec={}
  def capture(name,v):spec[name]=v
  en.save17=capture
  for kind,label,modes in [('17a','17a16',[0,1,2]),('19a','19a16',[1]),('19a','19aL',[2])]:
   en.pack(kind,16,label,modes)
   key='spec_'+label
   assert [q['sha']for q in spec[key]]==[q['sha']for q in tab17(key)]
  rows=[]
  for name in ext.variants:
   z=ext.pack17(name,out)
   rows.append({k:str(v)for k,v in z.items()})
   dst=work17/(name+'.bin')
   assert z['hash']==json.loads((pub17/'frozen.json').read_text())['files'][str(dst.relative_to(root))]
   if dst.exists():assert sha(dst)==z['hash']
   else:dst.write_bytes((out/(name+'.bin')).read_bytes())
   print(name,z['fixed'],sha(dst))
  assert rows==tab17('cards')
if __name__=='__main__':restore()
