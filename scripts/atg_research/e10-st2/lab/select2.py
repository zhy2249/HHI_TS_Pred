"""Prepare a separate ST2 HHI project for a frozen source subset and target family."""
from core import *
import argparse
p=argparse.ArgumentParser()
p.add_argument('mask',type=int,choices=range(16),help='H=1 S=2 P=4 F=8, add bits. 0=off')
p.add_argument('scope',type=int,choices=range(-1,20),help='-1 for all, 0..19 for a single target')
p.add_argument('dest',type=Path)
a=p.parse_args()
if not a.mask and a.scope!=-1:p.error('0 requires -1')
dst=a.dest.resolve()
if dst.exists()or proj.resolve()in dst.parents:p.error('select a fresh path outside HHI')
shutil.copytree(proj,dst,ignore=shutil.ignore_patterns('build','bin','lib','.git'))
f=dst/'source/Lib/CommonLib/TypeDef.h'
s=replace(f.read_text(),'#define JVET_BJUT_ATG_E10_ST2 15\n','#define JVET_BJUT_ATG_E10_ST2 '+str(a.mask)+'\n')
s=replace(s,'#define JVET_BJUT_ATG_E10_ST2_SCOPE -1\n','#define JVET_BJUT_ATG_E10_ST2_SCOPE '+str(a.scope)+'\n')
put(f,s)
print(f'E10-ST2-r1 mask={a.mask} scope={a.scope} identity=0x{0xE800+32*a.mask+a.scope+1:04X}' if a.mask else 'Current fallback')
print('HHI_JOBS=2 make -C',shlex.quote(str(dst)),'-j')
