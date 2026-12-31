"""Incremental private builds from the unforked E8.3 CMake tree, equivalent compilation flags."""
from pathlib import Path
import json,sys,subprocess,shlex,shutil,concurrent.futures

def link(dest,build,units,flags=()):
    dest=dest.resolve()
    build=build.resolve()
    dest.mkdir(exist_ok=True,parents=True)
    db=json.loads((build/'compile_commands.json').read_text())
    app=build/'source/App/DecoderApp'
    args=shlex.split((app/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
    args[args.index('-o')+1]=str(dest/'DecoderApp')
    objects={}
    for name,lib in units:
        row=next(e for e in db if e['file'].endswith('/'+name) and '/'+lib+'.dir/' in e['command'])
        cmd=shlex.split(row['command'])
        src=Path(row['file'])
        local=dest/name
        if not local.exists():shutil.copy2(src,local)
        obj=dest/(name+'.o')
        cmd=cmd[:cmd.index('-o')]+['-I'+str(src.parent),*flags,'-c',str(local),'-o',str(obj)]
        subprocess.run(cmd,check=True)
        objects.setdefault(lib,[]).append(str(obj))
    for lib,files in objects.items():
        arc='lib'+lib+'.a'
        copy=dest/arc
        shutil.copyfile(next((app/p).resolve() for p in args if p.endswith('/'+arc)),copy)
        subprocess.run(['ar','rcs',str(copy),*files],check=True)
        args=[str(copy) if p.endswith('/'+arc) else p for p in args]
    subprocess.run(args,cwd=app,check=True)
    print(dest.name,'OK',flush=True)
def combine(dest,build,variants):
    dest=dest.resolve();build=build.resolve()
    dest.mkdir(parents=True,exist_ok=True)
    app=build/'source/App/DecoderApp'
    args=shlex.split((app/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
    args[args.index('-o')+1]=str(dest/'DecoderApp')
    for lib in ['DecoderLib','CommonLib']:
        arc='lib'+lib+'.a'
        objs={p.name:str(p) for v in variants if (v/arc).exists() for p in v.glob('*.cpp.o') if Path('source/Lib',lib,p.name[:-2]).exists() or (lib=='CommonLib' and p.name.endswith('_avx2.cpp.o'))}
        if not objs:continue
        copy=dest/arc
        shutil.copyfile(next((app/p).resolve() for p in args if p.endswith('/'+arc)),copy)
        subprocess.run(['ar','rcs',str(copy),*objs.values()],check=True)
        args=[str(copy) if p.endswith('/'+arc) else p for p in args]
    subprocess.run(args,cwd=app,check=True)
if __name__=='__main__':
    combine(Path(sys.argv[1]),Path('build/vscode-r'),[Path(p).resolve() for p in sys.argv[2:]])
