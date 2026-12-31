from eleven import *
def gen():
 s=(lab11/'efficient11.hpp').read_text().replace(' Line11 table[49][N][2]{};',' Line11 table[49][N][2]{};\n uint16_t masks[49][2]{};')
 a=s.index(' void load(');b=s.index(' inline int project(',a)
 s=s[:a]+''' void load(const std::string&file,uint64_t key){
  static_assert(N==1,"one selected channel per lane");
  std::ifstream f(file,std::ios::binary);
  f.read((char*)table,sizeof table);f.read((char*)masks,sizeof masks);
  if(!f||f.peek()!=EOF)throw std::runtime_error("invalid direction matrix length");
  uint64_t d=0;for(size_t j=0;j<sizeof table;j++)d=d*65599+((const uint8_t*)table)[j];
  for(size_t j=0;j<sizeof masks;j++)d=d*65599+((const uint8_t*)masks)[j];
  if(key&&d!=key)throw std::runtime_error("invalid direction matrix fingerprint");
 }
 static inline __m256i choose(__m256i f,__m256i x,int mask){
  const auto m=_mm256_setr_epi16(1,2,4,8,16,32,64,128,256,512,1024,2048,4096,8192,16384,-32768);
  auto bits=_mm256_cmpeq_epi16(_mm256_and_si256(m,_mm256_set1_epi16(int16_t(mask))),m);
  return _mm256_blendv_epi8(f,x,bits);
 }
'''+s[b:]
 a=s.index('  slots[0]=v;');b=s.index('  return project11',a)
 s=s[:a]+'''  auto h=clamp96(_mm256_srai_epi16(_mm256_add_epi16(x,_mm256_set1_epi16(8)),4));
  auto query=choose(v,h,masks[t][1]);
  slots[0]=choose(v,h,masks[t][0]);
  auto w=_mm256_madd_epi16(query,state[t][0].beta.load());
'''+s[b:]
 put(lab11/'affinity11.hpp',s)
 s=(lab11/'joint11.hpp').read_text().replace('efficient11.hpp','affinity11.hpp')
 put(lab11/'fused11.hpp',s)
 s=(lab11/'trial11.cpp').read_text().replace('"joint11.hpp"','"fused11.hpp"')
 s=s.replace('bool Bank,int N,int B','bool Bank,int Mode,int B').replace('Tiny,Bank,N,B','Tiny,Bank,1,B').replace('"L"+to_string(!Bank)+to_string(N)','"S"+to_string(!Bank)+to_string(Mode)')
 a=s.index('  P11(0,1');b=s.index('  lines[j]',a)
 s=s[:a]+'''  P11(0,0,0,3)P11(0,0,1,3)P11(0,0,2,3)P11(0,0,3,3)P11(0,0,1,1)
  P11(0,1,0,3)P11(0,1,1,3)P11(0,1,2,3)P11(0,1,3,3)P11(0,1,1,1)
  P11(1,0,0,3)P11(1,0,1,3)P11(1,0,1,1)P11(1,1,1,3)
'''+s[b:]
 s=s.replace('tables/trial.csv','tables/fused.csv')
 put(lab11/'fused11.cpp',s)
if __name__=='__main__':gen()
