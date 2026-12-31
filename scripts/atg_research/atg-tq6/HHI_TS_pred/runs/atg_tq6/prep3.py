from reduce import *
def config(n,g):
 p=root6(n,g)
 import zipfile
 with zipfile.ZipFile(T5/'TQ5-HHI.zip')as z:
    for path in z.namelist():
        key=path[4:];s=(deploy/key).read_bytes()
        if key=='source/Lib/CommonLib/TypeDef.h':
            s=s.replace(b'#define JVET_BJUT_ATG_E10 0',b'#define JVET_BJUT_ATG_E10 %d'%g).replace(b'#define JVET_BJUT_TQ6 1',b'#define JVET_BJUT_TQ6 %d'%n)
        synced(p/key,s)
 print('mode',n,g,flush=True)
if __name__=='__main__':config(1,3)
