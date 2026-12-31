from export import *
mini=root/'slim'
def render():
 mini.mkdir(exist_ok=True)
 for child in ('source','cmake','models','cfg','thirdparty','scripts','tests'):
  shutil.copytree(proj/child,mini/child,dirs_exist_ok=True)
 for child in ('CMakePresets.json','CMakeLists.txt','README.md','Makefile','COPYING'):shutil.copy2(proj/child,mini/child)
 dest=mini/'source/Lib/CommonLib'
 f=dest/'TypeDef.h';s=f.read_text();s=s[:s.index('// 1..31: high-capacity')]+'''// Standalone: 63 is the five-branch lookup model.
'''+s[s.index('#ifndef JVET_BJUT_ATG_N4'):]
 put(f,replace(s,'JVET_BJUT_ATG_N4 < 0 || JVET_BJUT_ATG_N4 > 64','JVET_BJUT_ATG_N4 != 0 && JVET_BJUT_ATG_N4 != 63'))
 f=mini/'source/Lib/DecoderLib/VLCReader.cpp';put(f,replace(f.read_text(),'uiCode<=0x8f00 || uiCode>0x8f40','uiCode!=0x8f3f'))
 f=mini/'source/Lib/EncoderLib/VLCWriter.cpp';put(f,replace(f.read_text(),'pcSPS->nxMode>64','pcSPS->nxMode!=63'))
 values=[];body=['inline unsigned score(const Input&v,unsigned raw){',' const auto*x=v.x;',' int d0=0,d1=0,d2=0,d3=0;',' switch(v.kind){']
 for j in range(3):
  z,q=bank(63,j)
  body.append(' case '+str(j)+':')
  for i,r in enumerate(q['rules']):
   idx=' | '.join(f'(unsigned(x[{k}]<={t})<<{l})' for l,(k,t)in enumerate(zip(r['fields'],r['thresholds'])))
   body.append('  d'+str(i%4)+'+=lut['+str(len(values))+']['+idx+'];')
   values.append(' {'+','.join(map(str,r['weights']))+'},')
  body.append('  break;')
 body+=[' }',' return oddsRow(raw,std::clamp((d0+d1)+(d2+d3)+97,0,192)>>1);','}']
 put(dest/'N4Models.inl','constexpr int8_t lut[][64]={\n'+'\n'.join(values)+'\n};\n')
 put(dest/'NXScore.h','#pragma once\n#include "NXOdds.h"\n#include "N4Models.inl"\n'+'\n'.join(body)+'\n')
 log('L63',len(values))
def build():
 t=run(['make','-j'],mini,'build',env={'HHI_JOBS':'3'})
 for app in ('EncoderApp','DecoderApp','DecoderAnalyserApp'):shutil.copy2(mini/'bin/release'/app,mini/app)
 put(meta/'compact.json',{f:sha(mini/f)for f in ['EncoderApp','DecoderApp','DecoderAnalyserApp']})
 log('L63 OK',t)
if __name__=='__main__':render();build()
