"""Use the selected build's *actual* includes, definitions, and CommonLib archive."""
from pathlib import Path
import sys,shlex,json,subprocess
src=Path(__file__).resolve().parent
build,out=map(lambda x:Path(x).resolve(),sys.argv[1:3])
out.mkdir(exist_ok=True,parents=True)
db=json.loads((build/'compile_commands.json').read_text())
r=next(e for e in db if e['file'].endswith('/AtgPath.cpp') and '/CommonLib.dir/' in e['command'])
args=shlex.split(r['command'])
for name in ('check_update','pathcheck'):
    flags=args[:args.index('-o')]+['-UNDEBUG']
    if name=='check_update':flags+=['-fsanitize=undefined','-fno-sanitize-recover=all']
    if len(sys.argv)>3:
        flags[1:1]=['-I'+str(Path(sys.argv[3]).resolve())]
    subprocess.run(flags+[str(src/(name+'.cpp')),str(build/'lib/libCommonLib.a'),'-o',str(out/name)],check=True)
subprocess.run([str(out/'check_update')],check=True)
