from config import *
def program(g,x=0,kind='DecoderApp'):
 if g=='Current':return root/'bin/Current'/kind
 if g=='off':return root/'bin/0'/kind
 if x<50 and (kind!='EncoderApp' or not x):return root/'bin'/str(g)/kind
 return root/'bin'/label(g,x)/kind
def buildalt(g,x,opts=('DecoderApp',)):
 top=root/'builds'/str(g);build=top/'build/vscode-r';dest=root/'bin'/label(g,x)
 p=top/'source/Lib/CommonLib/Contexts.cpp'
 dest.mkdir(exist_ok=True);obj=dest/'Contexts.o'
 flags=build/'source/Lib/CommonLib/CMakeFiles/CommonLib.dir/flags.make'
 args=sum([shlex.split(a.split(' = ')[1])for a in flags.read_text().splitlines()if re.match(r'CXX_(DEFINES|INCLUDES|FLAGS) = ',a)],[])
 env=['-DJVET_BJUT_ATG_MA1='+str(x)]
 s=sha(root/'source.zip')
 if not obj.exists():
  run(['g++',*args,*env,'-c',p,'-o',obj],dest,'compile',10)
  put(dest/'ok.json',dict(j=g,x=x,release=s,object=sha(obj)))
 snap=rd(dest/'ok.json')
 assert snap==dict(j=g,x=x,release=s,object=sha(obj))
 for n in opts:
  path=dest/n
  if path.exists():continue
  cwd=build/'source/App'/n
  args=shlex.split((cwd/('CMakeFiles/'+n+'.dir/link.txt')).read_text())
  args[args.index('-o')+1]=str(path);args.insert(args.index('-o'),str(obj))
  subprocess.run(args,cwd=cwd,check=True)
  log('linked',g,x,n)
def tag(g,x):return 'EXPERIMENT: MA1-r1 group=%d variant=%d identity=0x%04X'%(g,x,identifier(g,x))
def ready(g):
 a=root/'bin'/str(g)/'built.json'
 return a.is_file()and rd(a)['source']==sha(root/'source.zip')
def waitbuild(g):
 t=time.time()+1700
 while not ready(g):
  assert time.time()<t
  if 'Traceback' in(root/'logs/compile').read_text():raise RuntimeError('compile check needed')
  time.sleep(5)
def probe(g,x,k):
 t=cases[k];f=root/'replay'/str(g)/k/(str(x)+'.bin');done=root/'tests/mini'/label(g,x)/k
 app=program(g,x)
 di=run([app,'-b',f,'--SEIDecodedPictureHash=1'],done,'dec',10)
 s=(done/'dec.log').read_text()
 assert tag(g,x)in s and re.findall(r'\[MD5:([\w,]+),\(OK\)\]',s)==t['md5'],(s[:250],k,x)
 log('OK',g,x,k,round(di['cpu'],3))
if __name__=='__main__':
 for g in map(int,sys.argv[1:]):
  waitbuild(g)
  for x in (0,4,7,10,30):probe(g,x,'LB_BQMall_s64_f32_q37')
  for x in extra(g):
   buildalt(g,x)
   probe(g,x,'LB_BQMall_s64_f32_q37')
  for x in (4,7,fullmap[g],70 if g==2 else 51):buildalt(g,x,('EncoderApp',))
  put(root/'bin'/str(g)/'extras.json',dict(source=sha(root/'source.zip'),profiles=extra(g)))
  log('group ready',g)
