"""Build the three native readers with a pre-existing matching HHI NJ3-Q2 host."""
import os, sys, json, pathlib, shlex, subprocess, hashlib
p=pathlib.Path
root=p(__file__).resolve().parents[2]
lab=root/'path33/lab'
work=root/'path35/work'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def build(host,selected):
 h=p(host).resolve()
 common=h/'source/Lib/CommonLib'
 base=root/'path21/work/Split21/Ctx.cpp'
 source=json.loads((root/'path35/release/frozen.json').read_text());plan=source['files']
 for rel,digest in plan.items():
  if (root/rel).exists()and p(rel).suffix not in ('','.o'):assert sha(root/rel)==digest,rel
 assert base.read_text()==(common/'Contexts.cpp').read_text().replace('"E10Models.inl"','"Contributions21.inl"')
 cfg=h/'build/vscode-r/source'
 def compile(f,which):
  src=h/'source/Lib'/which;flags=cfg/f'Lib/{which}/CMakeFiles/{which}.dir/flags.make'
  args=sum([shlex.split(v.split(' = ')[1])for v in flags.read_text().splitlines()if v.startswith('CXX_')],[])
  assert '-march=native'not in args and '-msse4.1'in args
  inc=['-I'+str(root/f'path{i}/lab')for i in (21,33,30,29,28,24)]+['-I'+str(src)]
  if os.getenv('D6_BUILD_PATH'):inc+=['-ffile-prefix-map='+str(root)+'='+os.getenv('D6_BUILD_PATH')]
  obj=f.with_suffix('.o')
  subprocess.run(['g++',*inc,*args,'-c',f,'-o',obj],check=True)
  return obj
 ctx=compile(base,'CommonLib')
 dr=cfg/'App/DecoderApp'
 for k in selected:
  assert k in ['Pool35','End35','Line35']
  impl=source['choice'] if k=='Line35'else k;out=work/impl;app=out/('Read'+impl)
  objects=[ctx]+[compile(f,'DecoderLib')for f in (work/k/'RouteVLC.cpp',out/'RouteBin.cpp',root/'path33/work/Slim30_Small/Syntax.cpp')]
  cmd=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
  i=cmd.index('-o');cmd[i+1]=app;cmd[i:i]=objects
  subprocess.run(cmd,cwd=dr,check=True)
  expected=plan[str(app.relative_to(root))]
  print(k,sha(app),'bit-identical'if sha(app)==expected else 'different build',flush=True)
  if os.getenv('D6_BUILD_PATH'):assert sha(app)==expected
if __name__=='__main__':build(sys.argv[1],sys.argv[2:]or ['Pool35','End35','Line35'])
