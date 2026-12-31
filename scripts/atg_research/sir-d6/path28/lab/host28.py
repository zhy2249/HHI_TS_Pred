from twentyeight import *
import shlex
def build(host):
 h=Path(host).resolve();b=h/'build/vscode-r/source/Lib/CommonLib/CMakeFiles/CommonLib.dir';u=h/'source/Lib/CommonLib'
 path=work21/'Split21';src=path/'Ctx.cpp';obj=path/'Ctx.o'
 assert src.read_text()==(u/'Contexts.cpp').read_text().replace('"E10Models.inl"','"Contributions21.inl"')
 flags=['g++','-I'+str(lab21),'-I'+str(lab),*['-I'+str(root/f'path{i}/lab')for i in range(20,1,-1)]]
 if os.getenv('D6_BUILD_PATH'):flags+=['-ffile-prefix-map='+str(root)+'='+os.getenv('D6_BUILD_PATH')]
 args=sum((shlex.split(v.split(' = ')[1])for v in (b/'flags.make').read_text().splitlines()if v.startswith('CXX_')),[])
 if not obj.is_file():
  subprocess.run(flags+['-I'+str(u),*args,'-c',src,'-o',obj],check=True)
  with obj.open('rb')as f:os.fsync(f.fileno())
 print('shared base',sha(obj))
if __name__=='__main__':build(sys.argv[1])
