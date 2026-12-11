#pragma once
#include <cstdlib>
#include <fstream>
#include <vector>
namespace TsPictureSignChoice
{
// Encoder-only reproduction of decisions from the two real post-quantization
// entropy streams. The normative reader takes this bit from its slice.
inline bool encoderChoice(int poc)
{
  static const auto modes=[](){
    const char *file=std::getenv("TS_R79_CHOICES");
    CHECK(!file || !file[0],"R79 requires the selected per-picture entropy choices");
    std::ifstream in(file);CHECK(!in,"cannot open R79 encoding choices");
    std::vector<uint8_t> result;int b;
    while(in>>b){CHECK(b!=0 && b!=1,"invalid R79 per-picture bit");result.push_back(uint8_t(b));}
    CHECK(!in.eof() || result.empty(),"invalid or empty R79 selection file");
    return result;
  }();
  CHECK(poc<0 || size_t(poc)>=modes.size(),"missing registered R79 picture choice");
  return modes[poc]!=0;
}
}
