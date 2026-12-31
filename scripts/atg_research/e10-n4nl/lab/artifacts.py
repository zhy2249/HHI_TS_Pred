from aggregate import *
from pathlib import Path
import shutil
pub=root/'release'
def package(f,arr):
 with zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED,compresslevel=5)as z:
  for k,p in sorted(arr):
   assert not k.startswith('/')and '..'not in Path(k).parts
   z.write(p,k)
 with zipfile.ZipFile(f)as z:
  assert not z.testzip()
  assert len(arr)==len(set(k for k,p in arr))==len(z.namelist())
  for k,p in arr:assert hashlib.sha256(z.read(k)).hexdigest()==sha(p)
 print(f.name,f.stat().st_size,len(arr),sha(f))
def srcpack():
 paths=['source','cfg','cmake','models','scripts','thirdparty','tests']
 targets=[f for path in paths for f in (proj/path).rglob('*')if f.is_file()]+[proj/n for n in ['CMakeLists.txt','CMakePresets.json','Makefile','COPYING','.clang-format','.clang-format-ignore']]
 flat=[(str(p.relative_to(proj)),p)for p in targets]
 assert not any('.git/'in k or '.codex/' in k or k.endswith(('.bin','.yuv','.o','.env','.pyc')) for k,p in flat)
 src=[(k,p)for k,p in flat if k.startswith('source/')]
 write(tables/'source_manifest.csv',[dict(file=k,B=p.stat().st_size,sha256=sha(p))for k,p in sorted(src)])
 package(pub/'source.zip',src)
 package(pub/'NL4-HHI.zip',flat+[('NL4.md',pub/'Build.md'),('NL4-modes.csv',tables/'catalog.csv')])
def deliver():
 folder=pub/'csv';folder.mkdir(exist_ok=True)
 for nm in ['catalog','overview','acceptance','branch','margins','direct','curves','points','results','size','timing','clock_points','timer','prefix','heads','integer_audit','native','off','training','work','iterations','source_manifest','features','observed','roles','timer_plan','base','inputs_master','g3_model']:
  f=tables/(nm+'.csv')
  if f.exists():shutil.copyfile(f,folder/f.name)
 shutil.copyfile(tables/'audit.json',folder/'audit.json')
 for f in tables.glob('N?_modes.csv'):shutil.copyfile(f,folder/f.name)
 for f in tables.glob('N?_costs.csv'):shutil.copyfile(f,folder/f.name)
 shutil.copyfile(meta/'catalog.csv',folder/'input_cases.csv')
 shutil.copyfile(meta/'frozen.json',folder/'frozen.json')
 docs=[(f.name,f) for f in pub.iterdir() if f.is_file()and f.suffix in ['.xlsx','.md','.html']]
 docs+=[(str(f.relative_to(pub)),f)for f in folder.iterdir()if f.is_file()]
 package(pub/'NL1-results.zip',docs)
 common=[(str(x.relative_to(root)),x)for x in lab.glob('*')if x.suffix in ('.py','.cpp','.inc','.h','.sh')and x.name not in ('replay_v1.cpp','replay_v2.cpp','price_v1.py')]
 common+=[(str(x.relative_to(root)),x)for x in models.iterdir()if x.is_file()and x.suffix in ('.json','.wts','.par','.inp','.done','.frozen')]
 common+=[('metadata/frozen.json',meta/'frozen.json'),('README.md',pub/'Build.md'),('plan.md',root/'plan.md')]
 common +=[(str(x.relative_to(root)),x)for x in tables.glob('*.csv') if x.name in ('features.csv','capture.csv','roles.csv','banks.csv','catalog.csv')]
 common +=[('data/input_cases.csv',meta/'catalog.csv')]
 package(pub/'NL1-lab.zip',common)
 put(pub/'SHA256SUMS',''.join(sha(f)+'  '+f.name+'\n'for f in sorted(pub.glob('*'))if f.is_file()and f.name!='SHA256SUMS'))
if __name__=='__main__':
 if 'source'in sys.argv:srcpack()
 if 'report'in sys.argv:deliver()

