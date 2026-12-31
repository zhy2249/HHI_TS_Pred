from thirtyfive import *
import tempfile
def replay():
 with tempfile.TemporaryDirectory(dir=p)as tmp:
  loc=Path(tmp)
  for f in root.iterdir():
   if f.name!='path35' and f.is_dir(): (loc/f.name).symlink_to(f,target_is_directory=True)
  replica=loc/'path35/work';replica.mkdir(parents=True)
  subprocess.run([work35/'train35','16'],cwd=loc,check=True)
  names=[]
  for mode in [16]:
   for ep in (0,1):
    f=f'P{mode}p{ep}.f32';a=sha(replica/f);b=sha(work35/f)
    assert a==b,(f,a,b)
    names.append(dict(mode=mode,phase=ep,digest=b,second=a))
  save35('repeat',names)
  print('reproduced',len(names))
if __name__=='__main__':replay()
