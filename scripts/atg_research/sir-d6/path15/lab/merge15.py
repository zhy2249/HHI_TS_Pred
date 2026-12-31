from precision15 import *
bundles={'A512':('J512','C3'),'A384':('K384','C3'),'B512':('R4J512','D4'),'B384':('R4K384','D4'),'B256':('R4J256','D4')}
def prepare():
 for nm,(r,k)in bundles.items():
  dst=work15/(nm+'.dat')
  b=np.fromfile(work15/(r+'.dat'),dtype='u1')
  a=np.fromfile(work15/(k+'.dat'),dtype='u1')
  b[:768]=a[:768];b[1528:1528+1536*16]=a[1528:1528+1536*16]
  dump(dst,b.tobytes())
if __name__=='__main__':prepare()
