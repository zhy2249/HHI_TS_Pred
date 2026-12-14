// Standalone check for a compiled R82 or R142 build, using an RA SPS RBSP.
// No picture data or search is needed to exercise the production SPS writer.
#include "CommonLib/Rom.h"
#include "DecoderLib/VLCReader.h"
#include "EncoderLib/VLCWriter.h"
#include <fstream>
#include <iostream>
#include <iterator>
#include <memory>

int main(int argc, char **argv)
{
  static_assert(SPS::tsProfileVersion == 82 || SPS::tsProfileVersion == 142);
  static_assert(SPS::m_tsTwoReferenceSkip && SPS::m_tsOnlineSkip);
  static_assert(SPS::m_tsTemporalMask == 7 && SPS::m_tsSignMarginMask == 3);
  if (argc < 2) return 2;
  std::ifstream file(argv[1], std::ios::binary);
  if (!file) return 2;
  initROM();
  try
  {
    InputBitstream bits;
    bits.getFifo().assign(std::istreambuf_iterator<char>(file), std::istreambuf_iterator<char>());
    bits.resetToStart();
    HLSyntaxReader reader;
    reader.setBitstream(&bits);
    auto sps = std::make_unique<SPS>();
    reader.parseSPS(sps.get());
    // The decoder derives InterRPL delta POCs without storing the
    // encoder's GOP entries. Restore only that writer-side input.
    if (sps->m_useInterRPL)
    {
      CHECK(sps->m_numRpl[RPL0] != unsigned(argc - 2),
            "Expected GOP order for " << sps->m_numRpl[RPL0] << " RPLs");
      for (unsigned i = 0; i < sps->m_numRpl[RPL0]; ++i)
        sps->m_rplList[RPL0].getReferencePictureList(i)->m_POCvalue = std::stoi(argv[i+2]);
    }
    OutputBitstream out;
    HLSWriter writer;
    writer.setBitstream(&out);
    writer.codeSPS(sps.get());
    CHECK(bits.getFifo() != out.getFifo(), "SPS round trip changed the payload");
    std::cout << "SPS round trip R" << SPS::tsProfileVersion << " bytes=" << out.getFifo().size() << '\n';
  }
  catch (const std::exception &e)
  {
    std::cerr << e.what() << '\n';
    destroyROM();
    return 1;
  }
  destroyROM();
  return 0;
}
