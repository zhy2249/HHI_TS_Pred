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
rows=[]
for mode in [3,0,1,2]:
 data,n=re.subn(rb'^#define JVET_BJUT_ATG_E10 3$',b'#define JVET_BJUT_ATG_E10 %d'%mode,newzip.read(typeh),flags=re.M)
 assert n==1
 (root/typeh).write_bytes(data)
 for lib in ['CommonLib','CommonAnalyserLib']:
  cmd=['/usr/bin/c++',*opts(lib)]
  tag=f'{mode}-{lib}'
  objs=[];texts=[]
  for ver,archive in [('old',oldzip),('new',newzip)]:
   (root/path).write_bytes(archive.read(path))
   if ver=='new':(root/inl).write_bytes(archive.read(inl))
   src=subprocess.check_output([*cmd,'-E','-P',path],cwd=root)
   obj=root/(tag+'-'+ver+'.o')
   subprocess.run([*cmd,'-c',path,'-o',obj],check=True,cwd=root)
   objs.append(obj.read_bytes());texts.append(src)
  assert objs[0]==objs[1],tag
  assert texts[0]==texts[1],tag
  rows.append(dict(macro=mode,target=lib,preprocessor_sha256=sha(texts[1]),object_sha256=sha(objs[1]),object_bytes=len(objs[1])))
  print('identical',tag,sha(objs[1])[:16],flush=True)
  with open('checks.csv','w',newline='')as f:
   w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
  os.sync() if False else None
(root/typeh).write_bytes(newzip.read(typeh))
