from twentyone import *
import shlex
def build(host):
 h=Path(host).resolve();common=h/'source/Lib/CommonLib';dec=h/'source/Lib/DecoderLib';cfg=h/'build/vscode-r/source'
 def flags(q):
  return sum([shlex.split(v.split(' = ')[1])for v in (cfg/f'Lib/{q}/CMakeFiles/{q}.dir/flags.make').read_text().splitlines()if v.startswith('CXX_')],[])
 entries=[
  (work15/'TagNode.cpp',work15/'obj/TagNode.o',15,dec),
  (root/'path2/work/StageBin.cpp',work15/'obj/StageBin.o',15,dec),
  (work16/'Sum384/Ctx.cpp',work16/'Sum384/Ctx.o',16,common),
  (work18/'Wave18/Stage18VLC.cpp',work18/'Wave18/Stage18VLC.o',18,dec)]
 for src,dst,k,path in entries:
  if dst.exists():continue
  dst.parent.mkdir(parents=True,exist_ok=True)
  args=['g++','-I'+str(root/f'path{k}/lab'),'-I'+str(lab),*['-I'+str(root/f'path{i}/lab')for i in range(k-1,1,-1)]]
  if os.getenv('D6_BUILD_PATH'):args+=['-ffile-prefix-map='+str(root)+'='+os.getenv('D6_BUILD_PATH')]
  subprocess.run([*args,'-I'+str(path),*flags(path.name),'-c',src,'-o',dst],check=True)
  with dst.open('rb')as f:os.fsync(f.fileno())
  print(dst.name,sha(dst))
if __name__=='__main__':build(sys.argv[1])
