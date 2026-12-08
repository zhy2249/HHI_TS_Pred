// Exercise the same signed-VLC writer and reader used for the initial PPS QP.
#include "EncoderLib/VLCWriter.h"
#include "DecoderLib/VLCReader.h"
#include <iostream>

class FieldWriter : public VLCWriter
{
public:
  using VLCWriter::setBitstream;
  using VLCWriter::xWriteSvlc;
};

class FieldReader : public VLCReader
{
public:
  using VLCReader::xReadSvlc;
};

int main()
{
  FieldWriter writer;
  FieldReader reader;
  for (int value = -26; value <= 37; ++value)
  {
    for (unsigned prefix = 0; prefix < 8; ++prefix)
    {
      OutputBitstream output;
      writer.setBitstream(&output);
      if (prefix) { output.write((1u << prefix) - 1, prefix); }
      writer.xWriteSvlc(value, "pps_init_qp_minus26");
      const unsigned bits = output.getNumberOfWrittenBits() - prefix;
      output.writeAlignZero();
      InputBitstream input;
      input.getFifo() = output.getFifo();
      if (prefix && input.read(prefix) != (1u << prefix) - 1) { return 1; }
      const auto payload = input.peekBits(bits);
      const auto before = input.getNumBitsLeft();
      reader.setBitstream(&input);
      int decoded;
      reader.xReadSvlc(decoded, "pps_init_qp_minus26");
      std::cout << "code " << value << ' ' << prefix << ' ' << bits << ' ' << payload << ' '
                << decoded << ' ' << before - input.getNumBitsLeft() << '\n';
    }
  }
}
