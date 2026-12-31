#include "profiles.hpp"
#include <iomanip>
#include <fstream>
#include <iostream>
#include <string>

using namespace geom;
void write(const std::string &path, const Bytes &data)
{
  std::ofstream out(path, std::ios::binary);
  out.write(reinterpret_cast<const char *>(data.data()), data.size());
  out.close();
  require(out.good(), "cannot write output");
}
int main(int argc, char **argv)
try
{
  if (argc < 3)
  {
    throw std::runtime_error("usage: encode trace.ev prefix [profile ...]");
  }
  std::ifstream stream(argv[1], std::ios::binary | std::ios::ate);
  auto          size = stream.tellg();
  require(stream && size > 0 && size % sizeof(Event) == 0, "invalid trace file");
  std::vector<Event> events(size / sizeof(Event));
  stream.seekg(0);
  stream.read(reinterpret_cast<char *>(events.data()), size);
  require(stream && events.back().ctx == TRM && events.back().bit == 1, "no termination");
  std::cout << std::setprecision(16);
  for (U i = 0; i < std::size(profiles); ++i)
  {
    auto p = profiles[i];
    if (argc > 3 &&
        std::find_if(argv + 3, argv + argc, [&](const char *name) { return std::string(name) == p.id; }) == argv + argc)
    {
      continue;
    }
    Bytes             bits;
    std::vector<Prob> probs;
    U                 shadow = 510;
    for (auto &e: events)
    {
      require(e.bit <= 1, "invalid event");
      if (e.ctx == TRM)
      {
        require(&e == &events.back() && e.range == shadow, "wrong terminal");
        if (!p.term)
        {
          break;
        }
      }
      auto q = probability(p.law, e.ctx, e.state, shadow);
      if (e.ctx < EP)
      {
        require(e.range == shadow && e.lps == lps(e.state, shadow), "reference probability mismatch");
        shadow = nextRange(e.state, shadow, e.bit);
      }
      probs.push_back(q);
      bits.push_back(e.bit);
    }
    auto   a = pack(p, probs, bits);
    Reader check;
    check.init(p, a.bytes);
    for (size_t j = 0; j < bits.size(); ++j)
    {
      require(bits[j] == check.read(probs[j]), "roundtrip mismatch");
    }
    check.finish();
    a.bytes.insert(a.bytes.begin(), 0xb0 + i);
    write(std::string(argv[2]) + "." + p.id, a.bytes);
    auto st = a.stats;
    if (p.kind == Geo)
    {
      require(std::abs(double(st.frontier) - std::log2(st.finalD) - st.lost - st.allocated) < 1e-4, "loss identity");
    }
    std::cout << p.id << " " << st.decisions << " " << st.fragments << " " << st.ideal << " " << st.allocated << " "
              << st.divergence << " " << st.raw << " " << st.back << " " << st.pass << " " << st.frontier << " "
              << st.support << " " << st.written << " " << st.physical << " " << st.lost << " " << st.finalD << " "
              << st.maxPatch << " " << st.terminal << " " << st.restored << " " << st.flipped << "\n";
  }
  return 0;
}
catch (const std::exception &e)
{
  std::cerr << e.what() << "\n";
  return 1;
}
