#include "DecApp.h"
#include "Capture.h"
#include <iostream>
#include <memory>
#include <string>
#include <vector>

int main(int argc, char **argv)
{
  if (argc != 5 || std::string(argv[1]) != "-b" || std::string(argv[3]) != "-o")
  {
    std::cerr << "CabacModelCollect -b Current.bin -o sample.cmt\n";
    return argc == 2 && std::string(argv[1]) == "--help" ? 0 : 1;
  }
  try
  {
#if ENABLE_SIMD_OPT
    read_x86_extension("");
#endif
    std::string check = "--SEIDecodedPictureHash=1";
    char *args[] = {argv[0], argv[1], argv[2], check.data(), nullptr};
    auto decoder = std::make_unique<DecApp>();
    if (!decoder->parseCfg(4, args)) return 1;
    cabacmodel::openTrace(argv[2], argv[4]);
    if (decoder->decode() != 0)
    {
      std::cerr << "Decoding mismatch, trace discarded\n";
      return 1;
    }
    cabacmodel::closeTrace();
    return 0;
  }
  catch (const std::exception &e)
  {
    std::cerr << "CabacModelCollect: " << e.what() << '\n';
    return 1;
  }
}
