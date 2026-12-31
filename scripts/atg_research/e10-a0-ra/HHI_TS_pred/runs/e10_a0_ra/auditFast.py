from pathlib import Path
import re,sys,zipfile,hashlib
orig,baseline,result = map(Path,sys.argv[1:4])
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(orig.read_bytes())=='161380f0edef65e94460ea8a4dd8630d6b1a84ef546c79f12ef66ef6a4921be9'
assert sha(baseline.read_bytes())=='e2fdb49ae52aca75b1f9973ef2ff2758db78ad2bc65959243887a55dd9986f36'
with zipfile.ZipFile(orig) as a,zipfile.ZipFile(baseline) as b,zipfile.ZipFile(result) as z:
 assert z.namelist()==a.namelist()
 assert all(e.filename.startswith('source/') for e in z.infolist())
 assert z.testzip() is None
 files=[e.filename for e in z.infolist() if not e.is_dir()]
 assert len(files)==len(set(files))==323
 assert sorted([p.partition('/')[2] for p in files])==sorted([e.filename.partition('/')[2] for e in b.infolist() if not e.is_dir()])
 names=[name for name in files if z.read(name)!=a.read(name)]
 print('entries',len(a.namelist()),'files',len(files),'edits', names)
 for name in names:
  old=set(a.read(name).splitlines());changes=[line.strip() for line in z.read(name).splitlines() if line not in old]
  assert not any(re.search(b'getenv|setenv|putenv|std::filesystem|std::ifstream',line) for line in changes)
 for i,g in enumerate(['final0','final1','final2','check3']):
  assert sorted(files)==sorted(p.relative_to(g).as_posix() for p in Path(g,'source').rglob('*') if p.is_file())
  for name in files:
   data=z.read(name)
   if name.endswith('CommonLib/TypeDef.h'):
    assert len(re.findall(rb'^#define JVET_BJUT_ATG_E10 3$',data,re.M))==1
    data=data.replace(b'#define JVET_BJUT_ATG_E10 3\n',b'#define JVET_BJUT_ATG_E10 %d\n'%i)
   assert data==Path(g,name).read_bytes(),(i,g,name)
 print('only group changed in build inputs of 0/1/2/3')
 for name in ['source/Lib/CommonLib/Contexts.cpp','source/Lib/CommonLib/TypeDef.h']:
  print(name,sha(z.read(name)))
 for i,s in enumerate(z.read('source/Lib/CommonLib/Contexts.cpp').decode().split('constexpr Gate gates[]={')[1:],1):
  ids=[int(x) for x in re.findall(r'\{(\d+),',s.split('};')[0])if int(x)!=65535]
  print('group',i,'temporal',sum(176<=x<320 for x in ids),'total',len(ids),'direct POC/TID',sum(x in (15,188) for x in ids))
 print('package',sha(result.read_bytes()))
