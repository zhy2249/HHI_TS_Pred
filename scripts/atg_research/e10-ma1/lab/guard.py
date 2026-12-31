from config import *
items=[]
for g in (1,2,3,0):
 a=root/'builds'/str(g);w=a/'build/vscode-r/source/Lib/CommonLib/CMakeFiles/CommonLib.dir/flags.make'
 args=sum([shlex.split(t.split(' = ')[1])for t in w.read_text().splitlines()if re.match('CXX_(DEFINES|INCLUDES|FLAGS) = ',t)],[])
 for x in [0,1,8,9,16,49,50,58,66,70,71]:
  r=subprocess.run(['g++',*args,'-DJVET_BJUT_ATG_MA1='+str(x),'-E',a/'source/Lib/CommonLib/Contexts.cpp','-o','/dev/null'],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
  ok=(x==0 if g==0 else x in plan(g))
  assert (r.returncode==0)==ok and (ok or b'MA1' in r.stderr)
  items.append(dict(group=g,variant=x,expected='pass'if ok else 'reject',exit=r.returncode))
write(tables/'guards.csv',items);print(len(items),'guard checks')

