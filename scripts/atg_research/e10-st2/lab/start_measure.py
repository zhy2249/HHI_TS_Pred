from core import *
def check():
  until=time.time()+800
  while not (tables/'native.csv').exists():
   assert time.time()<until
   assert 'Traceback'not in(root/'logs/native').read_text()
   time.sleep(4)
  assert len(rows(tables/'native.csv'))==10
def go():
  for label0,argv0 in [('pilot',['pilot']),('clock',[])]:
   with (root/'logs'/label0).open('a')as fp:
    r=subprocess.run([sys.executable,'-B','-u','measure.py',*argv0],stdout=fp,stderr=subprocess.STDOUT)
    if r.returncode:raise RuntimeError((root/'logs'/label0).read_text()[-750:])
if __name__=='__main__':
 check();go()
