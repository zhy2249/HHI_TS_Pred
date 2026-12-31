from design import *
from pathlib import Path
base=root/'anchor'
def create():
 base.mkdir(exist_ok=True)
 shutil.copytree(root/'m1/source',base/'source',dirs_exist_ok=True)
 cm=base/'source/Lib/CommonLib'
 f=cm/'TypeDef.h';a=f.read_text()
 a=a[:a.index('// E10-M1.')]+'''// ER1 fixed-design control. 0 = Current, 1..3 = original group architecture.
// REFERENCE: 0 original, 1 historic zero fit, 2 BVI-DVC zero fit.
// SCOPE: 0 whole parent, 1..6 one task, 7 union of tasks.
#ifndef JVET_BJUT_ATG_E10
#define JVET_BJUT_ATG_E10 3
#endif
#ifndef JVET_BJUT_ER_REFERENCE
#define JVET_BJUT_ER_REFERENCE 2
#endif
#ifndef JVET_BJUT_ER_SCOPE
#define JVET_BJUT_ER_SCOPE 0
#endif
#if JVET_BJUT_ER_REFERENCE<0 || JVET_BJUT_ER_REFERENCE>2 || JVET_BJUT_ER_SCOPE<0 || JVET_BJUT_ER_SCOPE>7
#error Invalid ER1 control
#endif
'''+a[a.index('#if JVET_BJUT_ATG_E10 <'):]
 put(f,a)
 f=cm/'CommonDef.h';a=f.read_text()
 start=a.index('constexpr unsigned limit = 3;');end=a.index('enum Inputs : unsigned',start)
 a=a[:start]+'''constexpr unsigned limit=31;
extern const unsigned erStage;
inline unsigned code(unsigned m){
 if((m&3)!=profile || m>limit)return 0;
 const unsigned t=m>>2;
 constexpr unsigned r0[4][8]={'''+','.join('{'+','.join(hex(mid('R0',g,j))for j in range(8))+'}'if g else '{}'for g in [0,1,2,3])+'''};
 if(!erStage)return r0[profile][t];
 return 0xd000u+profile*256+(erStage-1)*16+t;
}
inline unsigned fromCode(unsigned x){
 for(unsigned i=0;i<8;i++)if(x==code(4*i+profile))return 4*i+profile;
 return 0;
}
inline const char* stageName(){return erStage==2?"BVI-R1":erStage==1?"History-H":"Frozen-R0";}
inline bool erEnabled(unsigned m,unsigned f){
 constexpr unsigned ranges[]={'''+','.join(hex(i)for i in scope)+'''};
 return (ranges[m>>2]>>f)&1;
}
constexpr int encoderMode(){return int(profile+JVET_BJUT_ER_SCOPE*4);}
'''+a[end:]
 put(f,replace(a,'return m == profile && (inputs & flags) != 0;', 'return (m&3) == profile && (inputs & flags) != 0;'))
 f=cm/'Contexts.h';a=f.read_text()
 a=replace(a,'    if (!inter) return raw;','    if (!inter || !erEnabled(mode,families[ctx])) return raw;')
 a=replace(a,'    if (a.qp>0 && a.qp<=94) {','    if(!erEnabled(mode,families[ctx])){slot=-1;return raw;}\n    if (a.qp>0 && a.qp<=94) {')
 a=replace(a,'    if (g == 12) return raw;','    if(g==12||!erEnabled(mode,g))return raw;')
 put(f,a)
 f=cm/'E10Models.inl';a=f.read_text()
 a=a.replace('#pragma once','#pragma once\n#if JVET_BJUT_ATG_E10\nnamespace e10 { const unsigned erStage=JVET_BJUT_ER_REFERENCE; }\n#endif')
 for g,orig,nm in [(1,'weights','vrm'),(2,'coeff','w1'),(3,'joint','joint4'),(3,'fullScore','joint8')]:
  original=re.search(r'alignas\(64\)[^\n]+? '+orig+r'\[\]\[\d+\][^\n]*\n.*?\n\};',a,re.S)[0]
  lines=[]
  for i,role in [(2,'bvi'),(1,'legacy')]:
   code=(root/'models'/f'{role}{g}.inl').read_text()
   bank=re.search(r'alignas\(64\)[^\n]+? '+nm+r'\[\d+\]\[\d+\] = \{\n.*?\n\};',code,re.S)[0]
   lines+=['#'+('if'if i==2 else'elif')+' JVET_BJUT_ER_REFERENCE == '+str(i),bank.replace(' '+nm+'[',' '+orig+'[')]
  a=replace(a,original,'\n'.join([*lines,'#else',original,'#endif']))
 put(f,a)
 for path in ['App/EncoderApp/encmain.cpp','Lib/DecoderLib/VLCReader.cpp','Lib/EncoderLib/VLCWriter.cpp']:
  f=base/'source'/path;a=f.read_text().replace('e10::revision','e10::stageName()')
  a=a.replace('E10 Light model=%s sampling=%s group=%u identity=0x%04X','ER1 control model=%s sampling=%s mode=%u identity=0x%04X')
  a=a.replace('const unsigned id = e10::code(pcSPS->m_e10Mode);','const unsigned id = e10::code(pcSPS->m_e10Mode);\n          msg(INFO,"ER1 control encoder mode=%u identity=0x%04X\\n",pcSPS->m_e10Mode,id);')
  put(f,a)
def build(g):
 top=root/f'G{g}';top.mkdir(exist_ok=True)
 for k in ('cfg','cmake','scripts','tests','thirdparty','models'):
  shutil.copytree(proj/k,top/k,dirs_exist_ok=True)
 for k in ('CMakeLists.txt','COPYING','CMakePresets.json','Makefile','README.md'):shutil.copy(proj/k,top/k)
 shutil.copytree(base/'source',top/'source',dirs_exist_ok=True)
 f=top/'source/Lib/CommonLib/TypeDef.h';put(f,replace(f.read_text(),'#define JVET_BJUT_ATG_E10 3\n',f'#define JVET_BJUT_ATG_E10 {g}\n'))
 if g==3:r=run(['make','-j'],top,'build',env={'HHI_JOBS':'2'})
 else:
  run(['cmake','--preset','vscode-r','-G','Unix Makefiles','-DNX2_ENABLE_LINK_TIME_OPT=OFF'],top,'conf')
  r=run(['cmake','--build','build/vscode-r','--target','DecoderApp','EncoderApp','-j2'],top,'build')
 log('built',g,r)
 for st,z in [(2,'R1'),(0,'R0'),(1,'H')]:
  fol=root/'bin'/f'{z}_{g}';fol.mkdir(exist_ok=True);b=top/'build/vscode-r'
  if st!=2:
   flags=b/'source/Lib/CommonLib/CMakeFiles/CommonLib.dir/flags.make'
   opts=sum([shlex.split(l.split(' = ')[1])for l in flags.read_text().splitlines()if l.startswith('CXX_')],[])
   run(['g++',*opts,'-DJVET_BJUT_ER_REFERENCE='+str(st),top/'source/Lib/CommonLib/Contexts.cpp','-o',fol/'Contexts.o','-c'],fol,'context')
  for app in ['DecoderApp','EncoderApp']:
   if st==2:shutil.copy2(top/'bin/release'/app,fol/app)
   else:
    cwd=b/'source/App'/app;args=shlex.split((cwd/f'CMakeFiles/{app}.dir/link.txt').read_text())
    args[args.index('-o')+1]=str(fol/app);args.insert(args.index('-o'),str(fol/'Contexts.o'))
    subprocess.run(args,cwd=cwd,check=True)
  log('binary',g,z,sha(fol/'DecoderApp'))
 put(top/'ready.json',dict(group=g,source=sha(base/'source/Lib/CommonLib/E10Models.inl')))
if __name__=='__main__':
 create()
 for group in (3,2,1):
  if not(root/f'G{group}/ready.json').exists():build(group)
