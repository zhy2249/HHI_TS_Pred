"""Build only changed translation units with the reference CMake compiler and linker lines."""
import subprocess,json,sys,shlex
from pathlib import Path
def build(b,out,units=('BinDecoder',),defs=()):
 db=json.loads((b/'compile_commands.json').read_text())
 objects=[]
 for name in units:
  lib='CommonLib' if name=='AtgPath' else 'DecoderLib'
  row=next(z for z in db if z['file'].endswith('/'+name+'.cpp') and '/'+lib+'.dir/' in z['command'])
  cmd=shlex.split(row['command'])
  obj=out/(name+'.o')
  subprocess.run(cmd[:cmd.index('-o')]+list(defs)+['-I'+str(Path(row['file']).parent),'-c',str(out/(name+'.cpp')),'-o',str(obj)],check=True)
  objects.append(str(obj))
 work=b/'source/App/DecoderApp'
 argv=shlex.split((work/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
 argv[argv.index('-o')+1]=str(out/'DecoderApp')
 argv[1:1]=objects
 subprocess.run(argv,cwd=work,check=True)
if __name__=='__main__':
 from gen import write
 r=Path(sys.argv[1]).resolve()
 for opt in sys.argv[2:]:
  out=r/opt
  write(opt,out)
  build(r/'ref',out)
  print(opt,'built',flush=True)
