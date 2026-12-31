from nine import *
def gen():
 b=(lab9/'bake9.cpp').read_text().replace('move[96]','move[144]').replace('work/T16_', 'work/D16_').replace('Vec coeff[96]','Vec coeff[144]').replace('t<96;t++','t<144;t++').replace('t<6;t++','t<8;t++')
 b=b.replace('if(!index&&epoch==6)','if(false)')
 put(lab9/'bakedual.cpp',b)
 s=(lab9/'transport_int.hpp').read_text().replace('struct Updated9:','struct DualNet:').replace('Updated9','DualNet').replace('move[96]','move[144]').replace('110088+96*16','110088+144*16')
 s=s.replace('int raw_input=0','int branch=0,raw_input=0')
 s=s.replace('for(int i=1;i<4;i++)d=', 'for(int i=1;i<(branch==7?3:4);i++)d=')
 s=s.replace('  auto p=_mm256_madd_epi16(x,d);','''  if(branch){
   int a=role==37?0:clamp(fix3::scaleof(word.r)-fix3::scaleof(e.u),-16,16);
   auto read=[&](int i){return _mm256_cvtepi8_epi16(_mm_loadu_si128((const __m128i*)net.move[i]));};
   __m256i mix;
   if(branch>=5)mix=_mm256_slli_epi16(read(96+word.group),1);
   else{
    auto first=read(2*word.group),second=read(2*word.group+1);
    mix=branch==2||branch==4?_mm256_sub_epi16(second,first):_mm256_sub_epi16(_mm256_setzero_si256(),_mm256_add_epi16(first,second));
   }
   auto term=_mm256_mullo_epi16(_mm256_set1_epi16(int16_t(a)),mix);
   if(branch==3||branch==4||branch==6||branch==7)
    d=_mm256_add_epi16(d,_mm256_mulhrs_epi16(term,_mm256_set1_epi16(1472)));
   else x=_mm256_add_epi16(x,_mm256_mulhrs_epi16(term,_mm256_set1_epi16(16384)));
  }
  auto p=_mm256_madd_epi16(x,d);''')
 s=s.replace('policy=idx;amp=ratio;','branch=idx;policy=4;amp=ratio;')
 put(lab9/'dual_int.hpp',s)
 z=(lab9/'evaluate9.cpp').read_text().replace('transport_int.hpp','dual_int.hpp').replace('k<6;k++','k<8;k++').replace('"T16_"','"D16_"')
 z=z.replace('for(int amp:{0,128})','for(int amp:{-1,0,128})').replace('if(amp==0&&(k==0||j==4))continue;','if(amp!=128&&(k==0||j==4))continue;')
 z=z.replace('p.boot(".","path9/work/"+q+".int",k,amp);','p.boot(".","path9/work/"+q+".int",amp==-1?0:k,amp==-1?128:amp);')
 put(lab9/'evaldual.cpp',z)
 z=(lab9/'value9.py').read_text().replace('Ttrain16','Dtrain16').replace('T16_select','D16_select').replace("'trained'","'train_dual'").replace("'initial9'","'initial_dual'")
 put(lab9/'dualvalue.py',z)
if __name__=='__main__':gen()
