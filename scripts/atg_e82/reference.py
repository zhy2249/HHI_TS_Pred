"""Materialize the E8.1 branch control in a fresh directory. Never overwrite the working copy."""
from pathlib import Path
import shutil,sys,hashlib
home=Path(__file__).resolve().parent
root=home.parents[1]
dest=Path(sys.argv[1]).resolve()
dest.mkdir(parents=True,exist_ok=False)
for name in ['source','cmake','thirdparty','models','cfg','tests']:
    shutil.copytree(root/name,dest/name,ignore=shutil.ignore_patterns('version.h') if name=='source' else None)
for name in ['CMakeLists.txt','COPYING','README.md','Makefile','CMakePresets.json']:
    shutil.copyfile(root/name,dest/name)
(dest/'scripts').mkdir()
for p in (root/'scripts').glob('ts_*_test.cpp'):shutil.copyfile(p,dest/'scripts'/p.name)
shutil.copytree(home/'refsrc',dest,dirs_exist_ok=True)
(dest/'source/Lib/CommonLib/Atg82.h').unlink()
assert hashlib.sha256((dest/'source/Lib/CommonLib/AtgPath.cpp').read_bytes()).hexdigest()=='e8433752681fb3bcb020736fc779eda51d7b3370361964adf0e4386ad4ec4c0c'
print(dest)
