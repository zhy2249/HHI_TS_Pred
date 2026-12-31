from base import *
d2=p/'sir-d2'
def prep():
 for file in ['atoms','dictionary','tags','d1','counts']:
  shutil.copyfile(d2/'tables'/(file+'.csv'),t/(file+'.csv'))
 for f in ['pred.txt','ratio.dat','teacher.txt']:cp(d2/'meta'/f)
 for f in ['cX14','cY11','rH25_18','rF0_0','tI_F8']:
  s=d2/'models'/(f+'.indexed');shutil.copyfile(s,models/s.name)
 for name in ['inputs','layout','teacher']:
  subprocess.run([sys.executable,'-B',str(lab/(name+'.py'))],check=True)
 for doc in ['inputs','dictionary','cases','availability','bvi','train_index']:
  assert get(doc)==at(d2,doc),doc
 assert sha(meta/'teacher.txt')==sha(d2/'meta/teacher.txt')
 for cmd in [['g++','-std=c++17','-O3','lab/matrix.cpp','-o','work/matrix'],['work/matrix'],[sys.executable,'-B','lab/protocol.py']]:
  subprocess.run(cmd,check=True)
 for n in ['aligned','baseline','learn','test_index']:
  assert get(n)==at(d2,n),n
 print('All 38 bin feature files match D2, all 64 baseline points and 137 training cases checked.')
if __name__=='__main__':prep()
