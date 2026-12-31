from pathlib import Path as P
import csv,zipfile,hashlib,sys,re,subprocess,shlex,os,shutil
old,dest=map(P,sys.argv[1:3])
here=P.cwd()
oldzip=zipfile.ZipFile(old);newzip=zipfile.ZipFile(dest)
path='source/Lib/CommonLib/Contexts.cpp'
inl='source/Lib/CommonLib/E10Models.inl'
typeh='source/Lib/CommonLib/TypeDef.h'
root=here/'verify'
root.mkdir(exist_ok=True)
if not (root/'source').exists():oldzip.extractall(root)
assert set(newzip.namelist())-set(oldzip.namelist())=={inl}
def sha(data):return hashlib.sha256(data).hexdigest()
def opts(lib):
 f='HHI/build/vscode-r/source/Lib/CommonLib/CMakeFiles/'+lib+'.dir/flags.make'
 txt=P(f).read_text()
 return [x for l in txt.splitlines() if l.startswith(('CXX_DEFINES = ','CXX_INCLUDES = ','CXX_FLAGS = ')) for x in shlex.split(l.split(' = ')[1].replace(str(here/'HHI'),str(root)))]
for folder in ('thirdparty','models'):
 if not (root/folder).exists(): (root/folder).symlink_to(here/'HHI'/folder, target_is_directory=True)
cmd=['/usr/bin/c++',*opts('CommonLib')]
for ver,archive in [('old',oldzip),('new',newzip)]:
 (root/path).write_bytes(archive.read(path))
 pp=subprocess.check_output([*cmd,'-E','-P',path],cwd=root)
 P(ver+'.pp').write_bytes(pp)
