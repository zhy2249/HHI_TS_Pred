from pathlib import Path
import shlex,subprocess,os
root=Path(__file__).resolve().parents[1]; base=root/'HHI';lib=base/'source/Lib';build=base/'build/vscode-r/source'
dest=root/'bin';dest.mkdir(exist_ok=True)
def obj(name,t,flags):
 f=lib/t/(name+'.cpp');out=dest/(name+'.o')
 conf=build/'Lib'/t/'CMakeFiles'/(t+'.dir/flags.make')
 opts=sum([shlex.split(l.split(' = ')[1])for l in conf.read_text().splitlines()if l.startswith('CXX_')],[])
 subprocess.run(['g++',*opts,*flags,'-c',f,'-o',out],check=True)
 return out
def link(app,objs,out):
 p=build/'App'/app;cmd=shlex.split((p/f'CMakeFiles/{app}.dir/link.txt').read_text())
 i=cmd.index('-o');cmd[i+1]=out;cmd[i:i]=objs
 subprocess.run(cmd,cwd=p,check=True)
if __name__=='__main__':
 objs=[obj(n,'CommonLib' if i==0 else 'DecoderLib',['-DNX_CAPTURE=1'])for i,n in enumerate(['ContextModelling','BinDecoder','CABACReader','VLCReader'])]
 link('DecoderApp',objs,dest/'Observer')
