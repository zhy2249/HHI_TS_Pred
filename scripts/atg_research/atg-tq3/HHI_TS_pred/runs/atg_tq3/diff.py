from observe import *
from price_run import args,keys
from package import P0
D=R/'diff';D.mkdir(exist_ok=True);k=keys[1]
code=r'''
namespace tqpair {
template<class T> static unsigned h(const T&b,int mode=0){
 unsigned k=1;
 for(unsigned y=0;y<b.height;y++)for(unsigned x=0;x<b.width;x++){
   int a=b.at(x,y);k=k*65599u+unsigned(mode?std::abs(a):a);
 }return k;
}
bool encoder=false;
void log(TransformUnit&tu,CompID compID,CoeffBuf coeff,const CPelBuf&res,const QpParam&qp,int loc){
 if(compID!=COMP_Y||tu.cs->slice->m_poc)return;
 const auto b=tu.blocks[COMP_Y];if(b.width>32||b.height>32||tu.mtsIdx[COMP_Y]!=MtsType::DCT2_DCT2||TU::getNstIdx(tu,COMP_Y))return;
 using Key=std::tuple<int,int,int,int>;
 static std::map<Key,unsigned> sel;
 static FILE* out=nullptr;
 if(!out){
    out=fopen(encoder?"enc.txt":"dec.txt","w");if(!out)abort();
    if(encoder){
       FILE*f=fopen("dec.txt","r");char line[512];if(!f)abort();
       while(fgets(line,512,f)){
          int x,y,w,h;unsigned code;
          if(sscanf(line,"%d%d%d%d%u",&x,&y,&w,&h,&code)!=5)abort();
          sel[{x,y,w,h}]=code;
       }fclose(f);
    }
 }
 if(encoder&&sel.count({b.x,b.y,b.width,b.height})==0)return;
 const auto lev=h(tu.getCoeffs(COMP_Y),1);
 if(encoder&&lev!=sel.at({b.x,b.y,b.width,b.height}))return;
 fprintf(out,"%d %d %d %d %u %d %d %d %u %u %u %u %u %d\n",b.x,b.y,b.width,b.height,lev,loc,int(tu.cu->predMode),tu.lastPos[COMP_Y],h(coeff),h(res),h(tu.cs->getPredBuf(b)),h(tu.getCoeffs(COMP_Y)),int(tq3r::applies(tu,COMP_Y,qp)),qp.Qp(false));fflush(out);
}
}
'''
def add(name,s):
 i=s.index('void TrQuant::invTransformNxN')
 s='#include <map>\n'+s[:i]+code+s[i:]
 a='    xIT(tu, compID, tempCoeff, pResi);\n#if JVET_BJUT_TQ3_R1'
 return s.replace(a,'    xIT(tu, compID, tempCoeff, pResi);\n    tqpair::log(tu,compID,tempCoeff,pResi,cQP,0);\n#if JVET_BJUT_TQ3_R1').replace('    }\n#endif\n  }\n\n  // DTRACE_BLOCK_COEFF','    }\n    tqpair::log(tu,compID,tempCoeff,pResi,cQP,1);\n#endif\n  }\n\n  // DTRACE_BLOCK_COEFF')
for t in ['Decoder','Encoder']:
  relink(P0/'build/vscode-r',P0/'source/Lib','Diff'+t,t,[('TrQuant','Common')],lambda n,s:add(n,s).replace('bool encoder=false;','bool encoder='+('true' if t=='Encoder' else 'false')+';'))
  with open(D/(t+'.log'),'wb')as f:
    cmd=[str(R/'DiffDecoder'),'-b',R/'closed'/k/'new.bin'] if t=='Decoder'else args(k,R/'DiffEncoder',D,P0)
    proc=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,cwd=D)
    print(t,proc.returncode,flush=True)
