from core import *
assert sha(meta/'selection.json')=='1a4be31f3bf78f4951c9870f169ecb40618c65d7069c6bbdab64203e7a2b11d0'
for app,what in [('capture.py','test'),('reprice.py','test')]:
 with (root/'logs'/('test.'+app)).open('w')as out:
  subprocess.run([sys.executable,'-B','-u',app,what],cwd=lab,stdout=out,stderr=subprocess.STDOUT,check=True)
 log(app,'test done')
