from jobs import *
from create import HH
import shlex
db=jsonfile(HH/'build/vscode-r/compile_commands.json')
def compile_task(t,tag,opts):
 mod,n=t
 d,=[a for a in db if a['file'].endswith('/'+n+'.cpp')and ('/'+mod+'.dir/')in a['command']]
 c=shlex.split(d['command']);dst=R/(tag+'_'+n+'.o')
 cmd=c[:c.index('-o')]+opts+['-o',str(dst),'-c',d['file']]
 subprocess.run(cmd,cwd=HH/'build/vscode-r',check=True)
 return str(dst)
def make(tag,opts=[]):
 targets=[('CommonLib','DepQuant'),('EncoderLib','InterSearch'),('EncoderLib','IntraSearch'),('EncoderApp','encmain')]
 with ThreadPoolExecutor(3)as pool:obj=list(pool.map(lambda t:compile_task(t,tag,opts),targets))
 wd=P3/'bd/source/App/EncoderApp';args=shlex.split((wd/'CMakeFiles/EncoderApp.dir/link.txt').read_text())
 args=[a for a in args if 'encmain.cpp.o'not in a]
 args[args.index('-o')+1]=str(R/tag)
 i=args.index('-o');args[i:i]=obj
 subprocess.run(args,cwd=wd,check=True)
if __name__=='__main__':
 make(sys.argv[1],sys.argv[2:])
