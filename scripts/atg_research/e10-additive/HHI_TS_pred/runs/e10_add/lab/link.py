import shlex,re,sys,os,subprocess
from pathlib import Path as P
root=P.cwd()
def compile_obj(v,file,lib='CommonLib',opt='-O3'):
 repo=P(v).resolve()
 flags=(repo/f'build/source/Lib/{lib}/CMakeFiles/{lib}.dir/flags.make').read_text()
 par=[a for line in flags.splitlines() if re.match('CXX_(DEFINES|INCLUDES|FLAGS) = ',line) for a in shlex.split(line.split(' = ')[1])]
 obj=P(file).resolve().with_suffix('.o')
 subprocess.run(['/usr/bin/c++',*par,opt,'-c',file,'-o',obj],check=True)
 return str(obj)
def link(v,objs,dest,app='DecoderApp'):
 work=P(v).resolve()/('build/source/App/'+app)
 cmd=shlex.split((work/('CMakeFiles/'+app+'.dir/link.txt')).read_text())
 cmd[cmd.index('-o')+1]=str(P(dest).resolve())
 cmd[cmd.index('-o'):cmd.index('-o')]=objs
 subprocess.run(cmd,check=True,cwd=work)
if __name__=='__main__':
 link('g3',[compile_obj('g3',sys.argv[1])],sys.argv[2])
