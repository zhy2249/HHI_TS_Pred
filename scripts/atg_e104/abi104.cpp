#include "CommonLib/CommonDef.h"
#include "DecoderLib/BinDecoder.h"
#include "EncoderLib/BinEncoder.h"
#include "EncoderLib/CABACWriter.h"
#include "CommonLib/SequenceParameterSet.h"
#include <cstdio>
int main(){
#if JVET_BJUT_ATG_E104
  constexpr size_t cost=sizeof(e104::State);
#else
  constexpr size_t cost=0;
#endif
  std::printf("%zu %zu %zu %zu %zu %zu\n",sizeof(BinDecoder_Std),sizeof(BinEncoder_Std),sizeof(CABACWriter),sizeof(SPS),cost,sizeof(BinProbModel_Std));
}


