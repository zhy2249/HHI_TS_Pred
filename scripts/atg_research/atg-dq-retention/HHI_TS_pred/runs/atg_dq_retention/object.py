from instrument import *
def make(n,mod,fn,tag='Probe'):
 d,=[x for x in jsonfile(build/'compile_commands.json')if x['file'].endswith('/'+n+'.cpp')and '/'+mod+'Lib.dir/' in x['command']]
 f=S/(mod+'Lib')/(n+'.cpp');out=R/(tag+'_'+n+'.cpp');o=out.with_suffix('.o')
 out.write_text(fn(n,f.read_text()))
 cmd=shlex.split(d['command'])
 cmd=cmd[:cmd.index('-o')]+['-I'+str(f.parent),'-I'+str(S/'EncoderLib'),'-I'+str(R),'-o',str(o),'-c',str(out)]
 subprocess.run(cmd,check=True,cwd=build)
def link(tag='Probe'):
 cwd=build/'source/App/EncoderApp';q=shlex.split((cwd/'CMakeFiles/EncoderApp.dir/link.txt').read_text());q[q.index('-o')+1]=str(R/tag)
 q[q.index('-o'):q.index('-o')]=[str(R/(tag+'_'+n+'.o'))for n in ('DepQuant','IntraSearch','InterSearch')]
 subprocess.run(q,cwd=cwd,check=True)
if __name__=='__main__':make('DepQuant','Common',lambda n,s:patchdq(s))
