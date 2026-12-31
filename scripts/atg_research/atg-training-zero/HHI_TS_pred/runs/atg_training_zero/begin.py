from trees import *
import re
base=H/'source/App/CabacModelTraining'
for i in (1,2,3):
 d=R/f'compile{i}'
 for kind in ['CMakeLists.txt','CMakePresets.json','COPYING','Makefile','scripts','source','cmake','cfg','models','tests','thirdparty']:
    f=H/kind
    if f.is_dir():shutil.copytree(f,d/kind,dirs_exist_ok=True)
    else:synced(d/kind,f.read_bytes())
 p=d/'source/Lib/CommonLib/TypeDef.h';synced(p,p.read_text().replace('#define JVET_BJUT_ATG_E10 3',f'#define JVET_BJUT_ATG_E10 {i}'))
 name=f'build-{i}.log'
 run(d,['cmake','-S','.','-B','build','-DCMAKE_BUILD_TYPE=Release','-DNX2_ENABLE_LINK_TIME_OPT=OFF'],name)
 run(d,['cmake','--build','build','--target','DecoderApp','EncoderApp','-j5'],name)
 print('base ready',i,flush=True)
