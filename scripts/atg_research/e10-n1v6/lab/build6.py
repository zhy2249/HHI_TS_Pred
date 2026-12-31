from source6 import *
import tempfile,fcntl
basea='DecoderAnalyserApp'
chosen=[31,35,38,27,23,19,34,37]
def prog(i,exe='DecoderApp'):
 if i<=0:
  return (ab/'bin/Current'if i==0 else v5/'bin/38P'if i==-1 else root/'off/bin/release'if i==-2 else ab/'bin/3')/exe
 return bin0/str(i)/exe
def score(i):return compile_source(i,banks(i))
def unit(i,lib,f,txt):
 ref=basepath(i);z=lib.replace('Analyser','');dir0=ref/'source/Lib'/z
 op=root/'objects'/('r'if width(i)else'l')/lib/f/(hashlib.sha256(txt.encode()).hexdigest()[:20])
 op.mkdir(parents=True,exist_ok=True);src0=op/(f+'.cpp');obj=op/(f+'.cpp.o')
 with (op/'lock').open('w')as lock:
  fcntl.flock(lock,fcntl.LOCK_EX)
  if (op/'ok.json').exists():
   assert sha(obj)==rd(op/'ok.json')['object'];return obj
  put(src0,txt)
  u=run(['g++',*flags(lib,ref),'-I'+str(dir0),'-c',src0,'-o',obj],op,'compile')
  put(op/'ok.json',dict(source=sha(src0),object=sha(obj),peak=u['kib']))
 return obj
def replace_lib(ref,tmp,lib,objects):
 x=ref/'build/vscode-r/source/Lib'/lib.replace('Analyser','')
 txt=(x/f'CMakeFiles/{lib}.dir/link.txt').read_text()
 args=shlex.split(txt.splitlines()[0]);assert args[1]=='qc'
 ll=tmp/('lib'+lib+'.a')
 keep={f.name:f for f in objects}
 files=[keep.get(Path(v).name,(x/v).resolve())for v in args[3:]]
 assert all(t in files for t in objects)
 subprocess.run([args[0],'qcT',ll,*files],check=True)
 subprocess.run(['ranlib',ll],check=True);return ll
def build(i,exe='DecoderApp'):
 ref=basepath(i);dst=bin0/str(i);dst.mkdir(parents=True,exist_ok=True)
 el=prog(i,exe);stamp=dst/(exe+'.json');model=score(i)
 if stamp.is_file():
  assert rd(stamp)['sha']==sha(el)and rd(stamp)['model']==hashlib.sha256(model.encode()).hexdigest()
  return
 suf='Analyser'if exe==basea else'';lib='Common'+suf+'Lib'
 enc=exe=='EncoderApp';side='EncoderLib'if enc else'Decoder'+suf+'Lib'
 body=replace((oldcm/'Contexts.cpp').read_text(),'#include "E10Models.inl"',model)
 o=[unit(i,lib,'Contexts',body),unit(i,lib,'ContextModelling',armfront(i))]
 with tempfile.TemporaryDirectory(dir=dst)as temp:
  tmp=Path(temp);mod={lib:replace_lib(ref,tmp,lib,o)}
  if not(mask(i)&16):
   us=unit(i,side,'BinEncoder'if enc else'BinDecoder',binunit(enc,False))
   mod[side]=replace_lib(ref,tmp,side,[us])
  b=ref/'build/vscode-r/source/App'/exe.replace('Analyser','')
  cmds=shlex.split((b/f'CMakeFiles/{exe}.dir/link.txt').read_text())
  cmds[cmds.index('-o')+1]=str(el)
  for k,v in mod.items():
   mods=[u for u,t in enumerate(cmds) if Path(t).name==v.name];assert mods
   for u in mods:cmds[u]=str(v)
  subprocess.run(cmds,check=True,cwd=b)
 put(stamp,dict(mode=i,method=name(i),model=hashlib.sha256(model.encode()).hexdigest(),exe=exe,sha=sha(el)))
 subprocess.run(["sync","-f",str(dst)],check=True)
 log('built',i,exe)
def fullsource(i):
 ref=basepath(i)
 loc={f.relative_to(ref).as_posix():f for f in sorted((ref/'source').rglob('*'))if f.is_file()}
 loc['source/Lib/CommonLib/ContextModelling.cpp']=armfront(i).encode()
 loc['source/Lib/CommonLib/E10Models.inl']=score(i).encode()
 for enc,fn in [(True,'EncoderLib/BinEncoder.cpp'),(False,'DecoderLib/BinDecoder.cpp')]:
  loc['source/Lib/'+fn]=binunit(enc,bool(mask(i)&16)).encode()
 return loc
def wait(ref):
 while not (ref/'initial.time').exists():
  if (ref/'initial.err').exists()and 'Error 'in(ref/'initial.err').read_text():raise ValueError('build')
  time.sleep(3)
 assert rd(ref/'initial.time')['status']==0
def listbuild(keys,num):
 def lane(i):
  for v in keys[i::num]:
   while not all((root/'work'/f'{v}_{j}/ok.json').exists()for j in (0,1)):time.sleep(2)
   build(v)
 with cf.ThreadPoolExecutor(num)as pool:list(pool.map(lane,range(num)))
if __name__=='__main__':
 for grid in (True,False):
  wait(proj if grid else root/'plain')
  pool0=list(dict.fromkeys(chosen+[4,8,33,36]+selected()))
  listbuild([i for i in pool0 if i<=38 and bool(width(i))==grid],1)
  for i in chosen:
   if bool(width(i))==grid:
    for exe in ('EncoderApp',basea):build(i,exe)
 if not 'core'in sys.argv:listbuild([100+m0 for m0 in strict],1)
 log('all built')

