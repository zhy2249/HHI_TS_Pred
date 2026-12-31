from twentyone import *
from pathlib import Path
import tempfile,shutil
import fitaxis21,packed21,base21,integer21,shared21,package21,terms21,bits21,seal21
def regen():
 with tempfile.TemporaryDirectory(dir=work21)as folder:
  tmp=Path(folder);files=json.loads((pub21/'frozen.json').read_text())['files']
  L=tmp/'lab';B=tmp/'work';L.mkdir();B.mkdir()
  for x in ['train.gram','select.gram','train.mom','select.mom','s1_train.dyn','s2_train.dyn','s3_train.dyn']:
   (B/x).symlink_to(work21/x)
  for n in ['transfer21.cpp']:
   (L/n).symlink_to(lab21/n)
  def compare(key,rows):
   v=tab21(key);assert len(v)==len(rows),key
   for u,w in zip(v,rows):
    assert u.keys()==w.keys()
    for q in u:
     if u[q]!=str(w[q]):assert abs(float(u[q])-float(w[q]))<1.e-8*(1.+abs(float(w[q]))),(key,q)
  mods=[fitaxis21,packed21,base21,integer21,shared21,package21,terms21,bits21]
  prior=[(u,u.lab21,u.work21,u.save21)for u in mods]
  try:
   for u in mods:u.lab21=L;u.work21=B;u.save21=compare
   fitaxis21.axes();packed21.pack(B,False);base21.write()
   integer21.dynamic(list(shared21.labels))
   bits21.save('shared',B,False)
   package21.headers();package21.decoder();package21.cards()
  finally:
   for u,x,y,z in prior:u.lab21=x;u.work21=y;u.save21=z
  for f in [*L.glob('*'),*B.glob('*')]:
   if f.is_symlink():continue
   dest=(lab21 if f.parent==L else work21)/f.name
   ident=str(dest.relative_to(root))
   if ident in files:assert sha(f)==files[ident]
   if dest.is_file():assert dest.read_bytes()==f.read_bytes(),dest
   else:
    with dest.open('xb')as out:out.write(f.read_bytes());out.flush();os.fsync(out.fileno())
   if ident in files:print('recovered',ident,sha(dest))
 seal21.seal()
if __name__=='__main__':regen()
