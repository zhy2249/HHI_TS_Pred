from robust10 import *
def gen_int():
 src=(lab9/'bakedual.cpp').read_text().replace('path9/work/D16','path10/work/C16')
 src=src[:src.index('int main()')]+'''int main(int argc,char**argv){
 assert(argc==4);for(int t=atoi(argv[1]);t<atoi(argv[2]);t++)convert(t,atoi(argv[3]));
}
'''
 put(lab10/'cast10.cpp',src)
 src=(lab9/'dual_int.hpp').read_text()
 src=patch(src,' int branch=0,',' int rule=0;__m256i carry{};\\n int branch=0,')
 src=patch(src,'branch=idx;policy=4;','branch=6;rule=idx;policy=4;')
 src=patch(src,'  auto p=_mm256_madd_epi16(x,d);','''  if(rule){
   if(rule==3||rule==4){
    auto neg=_mm256_srai_epi16(_mm256_add_epi16(_mm256_min_epi16(x,_mm256_setzero_si256()),_mm256_set1_epi16(2)),2);
    x=_mm256_add_epi16(_mm256_max_epi16(x,_mm256_setzero_si256()),neg);
   }else{
    int m=rule<=2?1024:512;
    auto clip=_mm256_max_epi16(_mm256_set1_epi16(-m),_mm256_min_epi16(_mm256_set1_epi16(m),x));
    x=rule==7?_mm256_blend_epi16(clip,x,0xaa):clip;
   }
   carry=_mm256_sub_epi16(x,feed);
  }
  auto p=_mm256_madd_epi16(x,d);''')
 src=patch(src,'  if(!hist.ongoing)net.write(state,word,feed,y,value9(y));','''  if(!hist.ongoing){
   if(rule==2||rule==4||rule==6||rule==7)_mm256_storeu_si256((__m256i*)state.h,carry);
   net.write(state,word,feed,y,value9(y));
  }''')
 put(lab10/'integer10.hpp',src.replace('\\n','\n'))
if __name__=='__main__':gen_int()
