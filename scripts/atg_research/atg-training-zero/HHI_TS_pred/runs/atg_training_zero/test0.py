from bank import *
from zipfile import ZipFile
a=R/'macro0/HHI';z=W.parent/'CabacModelTraining-Z1-HHI.zip'
if not a.exists():
 with ZipFile(z)as zipf:zipf.extractall(a.parent)
p=a/'source/Lib/CommonLib/TypeDef.h';b=p.read_bytes()
if b'#define JVET_BJUT_ATG_E10 3' in b:
 synced(p,b.replace(b'#define JVET_BJUT_ATG_E10 3',b'#define JVET_BJUT_ATG_E10 0'))
assert b'#define JVET_BJUT_ATG_E10 0'in p.read_bytes()
run(a,['cmake','-S','.','-B','build','-DCMAKE_BUILD_TYPE=Release','-DNX2_ENABLE_LINK_TIME_OPT=OFF'],'macro0.log')
run(a,['cmake','--build','build','--target','EncoderApp','DecoderApp','CabacModelTraining','-j4'],'macro0.log')
app=a/'bin/release'
for mode in ('RA','LB'):
 path=X/f'pilot/{mode}/old0'
 out=R/'macro0'/mode;out.mkdir(exist_ok=True)
 for src in ('v.bin','enc.yuv'):synced(out/src,(path/src).read_bytes())
 run(out,[app/'DecoderApp','-b','v.bin','--OutputBitDepth=10','-o','dec.yuv','--SEIDecodedPictureHash=1'],out/'decode.log')
 assert sha(out/'dec.yuv')==sha(out/'enc.yuv')
 print('Macro 0',mode,'sha',sha(out/'dec.yuv'),flush=True)
 a0=out/'encoded';a0.mkdir(exist_ok=True)
 cmd=load(path/'command.json');cmd[0]=str(app/'EncoderApp')
 run(a0,cmd,a0/'encode.log')
 for src in ('v.bin','enc.yuv'):assert sha(a0/src)==sha(out/src)
 print('macro 0 native byte match',mode,flush=True)
save(R/'macro0/pass.json',dict(encoder=sha(app/'EncoderApp'),decoder=sha(app/'DecoderApp'),LB=sha(R/'macro0/LB/v.bin'),RA=sha(R/'macro0/RA/v.bin')))
