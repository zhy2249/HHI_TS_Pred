from seventeen import *
def build():
 source=(lab17/'controls17.hpp').read_text()
 z=source[:source.index(' Line11 gain[M]')]+''' uint16_t choose;
 uint8_t prior,step;
 uint8_t packed[M][16];
 inline __m256i expand(int j,__m256i&rate)const{
  auto u=_mm256_cvtepu8_epi16(_mm_loadu_si128((const __m128i*)packed[j]));
  auto right=_mm256_srli_epi32(u,20);
  auto left=_mm256_and_si256(_mm256_srli_epi32(u,4),_mm256_set1_epi32(15));
  rate=_mm256_or_si256(_mm256_sllv_epi32(_mm256_set1_epi32(1),left),_mm256_sllv_epi32(_mm256_set1_epi32(65536),right));
  return _mm256_sll_epi16(_mm256_and_si256(u,_mm256_set1_epi16(15)),_mm_cvtsi32_si128((step>>(4*j))&15));
 }
'''+source[source.index('};\ntemplate<int M>struct alignas(32)'):]
 z=z.replace('u.choose=r[0]+256*r[1];u.prior=256*r[2];','static_assert(sizeof u==width);std::memcpy(&u,r,width);').replace('choose(ctrl,hidden,param.prior)','choose(ctrl,hidden,256*param.prior)')
 z=z.replace('     u.gain[k].u[j]=int16_t((pair&15)<<e);\n     u.rate[k].u[j]=int16_t(1<<log);','')
 z=z.replace('  __m256i prev[M];','  __m256i prev[M],gain[M];').replace('auto b=_mm256_sub_epi16(a,_mm256_mulhrs_epi16(a,param.rate[j].load()));','__m256i rate;gain[j]=param.expand(j,rate);\n   auto b=_mm256_sub_epi16(a,_mm256_mulhrs_epi16(a,rate));')
 z=z.replace('param.gain[0].load()','gain[0]').replace('param.gain[1].load()','gain[1]')
 put(lab17/'bytes17.hpp',z.replace('feedback17','byte17'))
 z=(lab17/'engine17.hpp').read_text().replace('feedback17','byte17').replace('live17','pack17').replace('controls17.hpp','bytes17.hpp')
 put(lab17/'small17.hpp',z)
if __name__=='__main__':build()
