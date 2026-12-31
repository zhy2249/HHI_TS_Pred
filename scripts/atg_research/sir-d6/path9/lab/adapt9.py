from nine import *
def adapt():
 src=(lab8/'engine8.hpp').read_text()
 d=(srcdir/'trim.hpp').read_text()
 a=d[d.index(' inline void write(State&'):d.index('};\nstatic_assert(sizeof(Reduced)')]
 a=a.replace('__m256i b,int y','__m256i b,int y,int drive')
 a=a.replace('  auto diff=', '''  auto off=_mm256_cvtepi8_epi16(_mm_loadu_si128((const __m128i*)move[2*f.group+y]));
  auto term=_mm256_mullo_epi16(off,_mm256_set1_epi16(drive));
  auto bias=_mm256_sign_epi16(_mm256_srli_epi16(_mm256_add_epi16(_mm256_abs_epi16(term),_mm256_set1_epi16(4)),3),term);
  u=_mm256_add_epi16(u,bias);
  u=_mm256_max_epi16(_mm256_set1_epi16(-16128),_mm256_min_epi16(_mm256_set1_epi16(16128),u));
  auto diff=''')
 s=src.replace('#include "route8.hpp"','#include "compact8.hpp"')
 s=s.replace('PlainPath','Slot9').replace('EngineBody8','Physics9').replace('struct Joined: Physics9','struct Motion9: Physics9')
 s=s.replace('struct Physics9{\n Reduced net;', '''struct Updated9:Reduced{
 int8_t move[96][16]{};
 inline void read9(const string&file){
  ifstream in(file,ios::binary);in.read((char*)this,sizeof(*this));
  if(!in||in.peek()!=EOF)throw runtime_error("transport weights");
 }
'''+a+'''};
static_assert(sizeof(Updated9)==110088+96*16);
struct Physics9{
 Updated9 net;
 int raw_input=0,stage=0,policy=0,returned=0,amp=128;
 inline int value9(int y)const{
  int q=returned==512?512:2*returned+1,m=word.r==512?512:2*word.r+1;
  if(!policy)return 0;
  int z=0;
  if(policy==1||policy==4){
    z=fix3::roundi(355*stage,7);
    if(policy==4)z+=8*(fix3::scaleof(word.r)-fix3::scaleof(raw_input));
  }else if(policy==2)z=fix3::roundi(q-m,2);
  else if(policy==3)z=fix3::roundi(1024*y-q,3);
  else if(policy==5)z=fix3::roundi(1024*y-m,3);
  return clamp(fix3::roundi(clamp(z,-128,128)*amp,7),-128,128);
 }
''')
 s=s.replace('  last=fix3::project','  raw_input=role==37?512:e.u;stage=tick;\n  last=fix3::project')
 s=s.replace('net.write(state,word,feed,y);','net.write(state,word,feed,y,value9(y));')
 s=s.replace('  record=r;','  returned=record=r;')
 s=s.replace(' void load(const string&root,int stride,uint64_t fold=0,uint64_t stamp=0){\n  net.load(root+"/path6/work",fold);map.load(root,stamp);width=stride;reset();',''' void boot(const string&root,const string&file,int idx,int ratio){
  policy=idx;amp=ratio;net.read9(file);map.load(root,0);width=2048;filter.load(root,0);reset();''')
 s+='\nnamespace future9 {using Device=edge7::Motion9<path8::Coding8<true>>;}\n'
 put(lab9/'transport_int.hpp',s)
if __name__=='__main__':adapt()
