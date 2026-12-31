"""Select an MA1 variant in a fresh project copy."""
from core import *
import argparse
options={v['run']:v for v in rows(meta/'protocol.csv')}
options['off']=dict(group='0',code='0',identity='none')
p=argparse.ArgumentParser()
p.add_argument('variant',help='off, G1_A4, G2_B7, G3_D13, ... See metadata/protocol.csv.')
p.add_argument('dest',type=Path)
a=p.parse_args()
if a.variant not in options:p.error('Unknown profile. Use the exact run column of metadata/protocol.csv.')
v=options[a.variant];target=a.dest.resolve()
if target.exists() or proj.resolve() in target.parents:p.error('Use a fresh path outside the HHI directory')
shutil.copytree(proj,target,ignore=shutil.ignore_patterns('.git','bin','lib','build'))
f=target/'source/Lib/CommonLib/TypeDef.h'
t=replace(f.read_text(),'#define JVET_BJUT_ATG_E10 3\n','#define JVET_BJUT_ATG_E10 '+v['group']+'\n')
put(f,replace(t,'#define JVET_BJUT_ATG_MA1 0\n','#define JVET_BJUT_ATG_MA1 '+v['code']+'\n'))
print(a.variant,v['group'],v['code'],v['identity'])
print('HHI_JOBS=2 make -C',shlex.quote(str(target)),'-j')
