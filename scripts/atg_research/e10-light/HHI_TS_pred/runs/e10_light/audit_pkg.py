import sys,re,os,hashlib,zipfile
from pathlib import Path as P
def sha(z):return hashlib.sha256(z.read_bytes()).hexdigest()
z0,prior,origin,z=map(P,sys.argv[1:])
assert [sha(p) for p in (z0,prior,origin)]==['e2fdb49ae52aca75b1f9973ef2ff2758db78ad2bc65959243887a55dd9986f36','4bf12da8e5cafaee89ab4bef9a550122d558ecdc3fb4a09ac81c2dcfc7c2b787','161380f0edef65e94460ea8a4dd8630d6b1a84ef546c79f12ef66ef6a4921be9']
with zipfile.ZipFile(z0) as base,zipfile.ZipFile(prior) as old,zipfile.ZipFile(origin) as og,zipfile.ZipFile(z)as out:
 assert out.testzip() is None and out.namelist()==old.namelist()==og.namelist()
 paths=[n for n in out.namelist() if not n.endswith('/')]
 assert len(paths)==len(set(paths))==323
 assert sorted(paths)==sorted('source/'+n.split('/',1)[1] for n in base.namelist() if not n.endswith('/'))
 assert len(out.namelist())==343
 files={f:out.read(f) for f in paths}; changed=[n for n in paths if files[n]!=old.read(n)]
 print('Package',sha(z),z.stat().st_size,len(paths),'files',len(changed),'changes vs RA1')
 print('\n'.join(changed))
 for n in changed:
  lines=set(files[n].splitlines())-set(old.read(n).splitlines())
  assert not any(re.search(rb'(?:HHI_ATG_|getenv\(|putenv\(|std::ifstream|/home/|/tmp/)',line) for line in lines),n
 for i,v in enumerate(['g0','g1','g2','g3','checked']):
  i=min(i,3)
  assert sorted(paths)==sorted(x.relative_to(v).as_posix() for x in P(v,'source').rglob('*') if x.is_file())
  for name in paths:
   data=files[name]
   if name.endswith('CommonLib/TypeDef.h'):
    data,m=re.subn(rb'^#define JVET_BJUT_ATG_E10 3$',b'#define JVET_BJUT_ATG_E10 %d'%i,data,flags=re.M);assert m==1
   assert data==P(v,name).read_bytes(),(i,v,name)
  print(v,'byte-identical except selected group',i)
