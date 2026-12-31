"""Relink variants with unchanged archive order. Confirm reference by comparing text dumps."""
from pathlib import Path
from lifetime import render,base
import subprocess,shlex,sys,shutil,json
def build(r,tag):
    build=r/'on'
    out=r/('eval-'+tag)
    render(tag,out)
    src=out/'BinDecoder.cpp'
    f=json.loads((build/'compile_commands.json').read_text())
    e=next(v for v in f if v['file'].endswith('/BinDecoder.cpp') and '/DecoderLib.dir/' in v['command'])
    a=shlex.split(e['command'])
    obj=out/'BinDecoder.cpp.o'
    subprocess.run(a[:a.index('-o')]+['-I'+str(Path(e['file']).parent),'-c',str(src),'-o',str(obj)],check=True)
    lib=out/'libDecoderLib.a'
    shutil.copyfile(build/'lib/libDecoderLib.a',lib)
    subprocess.run(['ar','rcs',str(lib),str(obj)],check=True)
    work=build/'source/App/DecoderApp'
    cmd=shlex.split((work/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
    cmd[cmd.index('-o')+1]=str(out/'DecoderApp')
    cmd=[str(lib) if arg.endswith('/libDecoderLib.a') else arg for arg in cmd]
    subprocess.run(cmd,cwd=work,check=True)
if __name__=='__main__':
    for k in sys.argv[2:]:
        build(Path(sys.argv[1]).resolve(),k)
        print(k,'OK',flush=True)
