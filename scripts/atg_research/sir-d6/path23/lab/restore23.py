from twentythree import *
import root23,pack23,make23,core23,emit23,seal23
import tempfile
def restore():
 assert sha(pub23/'frozen.json')=='1f5746b1c93497b2736a385b6a65748db4d7d1b1fa28baa2513ab3900e33daf5'
 with tempfile.TemporaryDirectory(dir=work23)as dr:
  wd=Path(dr)/'work';ld=Path(dr)/'lab';wd.mkdir();ld.mkdir()
  for f in [work23/'routing.keys',work23/'sparse.f32',*work23.glob('pulse_*_*.f32')]:
   if f.exists():(wd/f.name).symlink_to(f)
  def compare(tag,rows):
   assert tab23(tag)==[{k:str(v)for k,v in q.items()}for q in rows],tag
  import quant23
  mods=[root23,pack23,make23,core23,emit23,quant23]
  try:
   for mod in mods:mod.lab23=ld;mod.work23=wd;mod.save23=compare
   root23.batch();make23.cards();core23.generate();emit23.generate()
  finally:
   for mod in mods:mod.lab23=lab23;mod.work23=work23;mod.save23=save23
  for f in [*wd.glob('*'),*ld.glob('*')]:
   if f.is_symlink():continue
   target=(lab23 if f.parent==ld else work23)/f.name
   if target.exists():assert target.read_bytes()==f.read_bytes(),target
   else:pack23.write23(target,f.read_bytes())
   print('recovered',f.name,sha(target))
 seal23.seal()
if __name__=='__main__':restore()
