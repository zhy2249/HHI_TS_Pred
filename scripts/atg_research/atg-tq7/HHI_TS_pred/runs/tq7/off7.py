from light7 import *
from zipfile import ZipFile
C0=f/'C2zero/HHI'
if __name__=='__main__':
 with ZipFile(deploy/'TQ7-C2-HHI.zip')as z:
    assert z.testzip()==None
    z.extractall(C0.parent)
 p=C0/'source/Lib/CommonLib/TypeDef.h'
 assert p.read_text().count('#define JVET_BJUT_TQ7 2')==1
 p.write_text(p.read_text().replace('#define JVET_BJUT_TQ7 2','#define JVET_BJUT_TQ7 0'))
