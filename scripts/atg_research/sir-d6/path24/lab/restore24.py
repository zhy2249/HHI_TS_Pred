from twentyfour import *
import tempfile,code24,pack24,supply24,main24,emit24,test24,seal24
def restore():
 assert sha(pub24/'frozen.json')=='423c95ca0128020569c6457ffa2c1d5f717e942633db8a361afecb90e9b4ada4'
 with tempfile.TemporaryDirectory(dir=work24)as td:
  td=Path(td);lab=td/'lab';wk=td/'work';lab.mkdir();wk.mkdir()
  for k in ['select.plane','train.plane','select.gram','train.gram']:(wk/k).symlink_to(work24/k)
  for k in ['flat24.hpp','flat24.cpp']:(lab/k).symlink_to(lab24/k)
  modules=[code24,pack24,supply24,main24,emit24,test24]
  def check(tag,rows):
   prior=tab24(tag)
   assert len(prior)==len(rows),tag
   for v,q in zip(prior,rows):
    for k,a in q.items():
     if v[k]!=str(a):assert abs(float(v[k])-float(a))<1e-8*(1+abs(float(v[k]))),(tag,k)
  try:
   for m in modules:m.lab24=lab;m.work24=wk;m.save24=check
   code24.construct();supply24.deploy(True);test24.gen();pack24.pack();main24.generate();emit24.gen()
  finally:
   for m in modules:m.lab24=lab24;m.work24=work24;m.save24=save24
  for f in [*wk.iterdir(),*lab.iterdir()]:
   if f.is_symlink():continue
   target=(lab24 if f.parent==lab else work24)/f.name
   pack24.deposit(target,f.read_bytes())
   assert sha(target)==sha(f)
   print('restored',target.name,sha(f))
 seal24.lock()
if __name__=='__main__':restore()
