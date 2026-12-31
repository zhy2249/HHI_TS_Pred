"""Restore an independent E8.2 or the original unfused E8.3 execution in a new copy."""
from pathlib import Path
import sys,shutil
t=Path(__file__).resolve().parent
root=t.parents[1]
target=Path(sys.argv[1]).resolve()
if sys.argv[2] not in ('E82','V1'):raise ValueError('choose E82 or V1')
target.mkdir(exist_ok=False,parents=True)
for name in ['source','cmake','thirdparty','cfg','models','tests']:
    shutil.copytree(root/name,target/name,ignore=shutil.ignore_patterns('version.h') if name=='source' else None)
for name in ['COPYING','README.md','CMakePresets.json','CMakeLists.txt','Makefile']:
    shutil.copyfile(root/name,target/name)
(target/'scripts').mkdir()
for f in (root/'scripts').glob('ts_*_test.cpp'):shutil.copyfile(f,target/'scripts'/f.name)
if sys.argv[2]=='E82':
    shutil.copytree(t/'base82',target,dirs_exist_ok=True)
    for f in (target/'source/Lib/CommonLib').glob('Atg83*.h'):f.unlink()
else:
    shutil.copyfile(t/'reference/BinDecoder.cpp',target/'source/Lib/DecoderLib/BinDecoder.cpp')
    f=target/'source/App/DecoderApp/decmain.cpp'
    f.write_text(f.read_text().replace(' implementation=J1',''))
    (target/'source/Lib/CommonLib/Atg83Direct.h').unlink()
print(target)
