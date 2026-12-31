from pathlib import Path
import hashlib,zipfile,sys,copy
org,pack,folder=map(Path,sys.argv[1:])
with zipfile.ZipFile(org) as a:
 assert list(set(x for x in a.namelist() if not x.endswith('/'))-set(p.relative_to(folder).as_posix() for p in (folder/'source').rglob('*') if p.is_file()))==[]
 assert len([p for p in (folder/'source').rglob('*') if p.is_file()])==323
 with zipfile.ZipFile(pack,'w') as b:
  for ent in a.infolist():
   b.writestr(copy.copy(ent),b'' if ent.is_dir() else (folder/ent.filename).read_bytes(),compresslevel=9)
 with zipfile.ZipFile(pack) as b:
  assert a.namelist()==b.namelist() and not b.testzip()
  print(len(b.namelist()), [name for name in a.namelist() if a.read(name)!=b.read(name)])
print(hashlib.sha256(pack.read_bytes()).hexdigest())
