"""Diagnostic GCC feedback only, isolated in the BinDecoder unit. No evaluation stream used in training."""
from pathlib import Path
import sys,subprocess,shlex,json,shutil,re,os,hashlib
from entropy import gen
root=Path(sys.argv[1]).resolve()
tag=sys.argv[2]; dest=root/tag
gen(dest,'P' if 'P' in tag else '')
build=Path('build/vscode-r').resolve()
row=next(e for e in json.loads((build/'compile_commands.json').read_text()) if e['file'].endswith('/BinDecoder.cpp') and '/DecoderLib.dir/' in e['command'])
co=shlex.split(row['command']);base=Path(row['file']).parent
obj=dest/'BinDecoder.cpp.o'
app=build/'source/App/DecoderApp'
link=shlex.split((app/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
lib=dest/'libDecoderLib.a'
shutil.copyfile(next((app/p).resolve() for p in link if p.endswith('libDecoderLib.a')),lib)
link=[str(lib) if p.endswith('libDecoderLib.a') else p for p in link]
link[link.index('-o')+1]=str(dest/'DecoderApp')
def compile(feedback):
    flag='-fprofile-use' if feedback else '-fprofile-generate'
    subprocess.run(co[:co.index('-o')]+[flag,'-I'+str(base),'-c',str(dest/'BinDecoder.cpp'),'-o',str(obj)],check=True)
    subprocess.run(['ar','rcs',str(lib),str(obj)],check=True)
    subprocess.run(link+[flag],cwd=app,check=True)
compile(False)
s=Path(sys.argv[3])
cases=[x for x in json.loads((s/'finaldev/marked.json').read_text()) if x['mode']==5]
assert len(cases)==8
for case in cases:
    f=s/'finaldev'/case['case']/'2_plainwide/trial.bin'
    assert hashlib.sha256(f.read_bytes()).hexdigest()==case['sha256']
    o=subprocess.run([str(dest/'DecoderApp'),'-b',str(f)],capture_output=True,check=True)
    assert (o.stdout+o.stderr).count(b'(OK)')==8
    print(case['case'],flush=True)
compile(True)
