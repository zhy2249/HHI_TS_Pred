from export import *
mini=root/'spv'
def render():
 mini.mkdir(exist_ok=True)
 for child in ('source','cmake','models','cfg','thirdparty','scripts','tests'):
  shutil.copytree(proj/child,mini/child,dirs_exist_ok=True)
 for child in ('CMakePresets.json','CMakeLists.txt','README.md','Makefile','COPYING'):shutil.copy2(proj/child,mini/child)
 dest=mini/'source/Lib/CommonLib'
 f=dest/'TypeDef.h';s=f.read_text();s=s[:s.index('// 1..31: high-capacity')]+'''// Standalone: 43 is the S+P+V lookup model.
'''+s[s.index('#ifndef JVET_BJUT_ATG_N1'):]
 put(f,replace(s.replace("#define JVET_BJUT_ATG_N1 63","#define JVET_BJUT_ATG_N1 43"),'JVET_BJUT_ATG_N1 < 0 || JVET_BJUT_ATG_N1 > 64','JVET_BJUT_ATG_N1 != 0 && JVET_BJUT_ATG_N1 != 43'))
 f=mini/'source/Lib/DecoderLib/VLCReader.cpp';put(f,replace(f.read_text(),'uiCode<=0x9100 || uiCode>0x9140','uiCode!=0x912b'))
 f=mini/'source/Lib/EncoderLib/VLCWriter.cpp';put(f,replace(f.read_text(),'pcSPS->n1Mode>64','pcSPS->n1Mode!=43'))
 values=[];body=['unsigned predict(const Input&v,unsigned c,unsigned raw){',' if(!(v.active&11))return raw;',' v.x[0]=uint8_t(c);v.x[1]=uint8_t(raw>>1);',' const auto*x=v.x;',' int d0=0,d1=0,d2=0,d3=0;',' switch((c>=10)+(c>=16)+(c>=21)){']
 for j in range(4):
  z,q=bank(43,j)
  body.append(' case '+str(j)+':')
  for i,r in enumerate(q['rules']):
   idx=' | '.join(f'(unsigned(x[{k}]<={t})<<{l})' for l,(k,t)in enumerate(zip(r['fields'],r['thresholds'])))
   body.append('  d'+str(i%4)+'+=lut['+str(len(values))+']['+idx+'];')
   values.append(' {'+','.join(map(str,r['weights']))+'},')
  body.append('  break;')
 body+=[' }',' return oddsRow(raw,std::clamp((d0+d1)+(d2+d3)+97,0,192)>>1);','}']
 put(dest/'N1Models.inl','constexpr int8_t lut[][64]={\n'+'\n'.join(values)+'\n};\n')
 put(dest/'N1Score.h','#pragma once\n#include "N1Odds.h"\n#include "N1Models.inl"\n'+'\n'.join(body)+'\n')
 log('L43',len(values))
def build():
 t=run(['make','-j'],mini,'build',env={'HHI_JOBS':'3'})
 for app in ('EncoderApp','DecoderApp','DecoderAnalyserApp'):shutil.copy2(mini/'bin/release'/app,mini/app)
 put(meta/'spv.json',{f:sha(mini/f)for f in ['EncoderApp','DecoderApp','DecoderAnalyserApp']})
 log('L43 OK',t)
if __name__=='__main__':render();build()
