// Decoder-only costs on a fixed, precomputed event schedule. This does not
// measure a complete video decoder, model updates, or encoder statistics.
#include "profiles.hpp"
#include <ctime>
#include <fstream>
#include <iostream>
#include <string>
using namespace geom;

struct Job
{
  Profile             p;
  Bytes               payload;
  std::vector<double> times;
};

int main(int argc, char **argv)
{
  require(argc == 2, "need a captured stream");
  std::ifstream file(argv[1], std::ios::binary);
  require(bool(file), "file missing");
  std::vector<Prob> q;
  Bytes             bits;
  Event             e;
  while (file.read(reinterpret_cast<char *>(&e), sizeof(e)))
  {
    if (e.ctx == TRM)
    {
      break;
    }
    q.push_back(probability(State15, e.ctx, e.state, e.range));
    bits.push_back(e.bit);
  }
  require(!bits.empty(), "no events");
  std::vector<Job> jobs;
  for (auto p: profiles)
  {
    std::string s = p.id;
    if (s == "q15-lift" || s == "ac32-mid" || s == "rans32" || s == "q15-flat" || s == "q15-full")
    {
      jobs.push_back(Job { p, pack(p, q, bits).bytes, {} });
    }
  }
  for (int r = 0; r <= 10; r++)
  {
    for (auto &job: jobs)
    {
      auto start = std::clock();
      for (int rep = 0; rep < 3; rep++)
      {
        Reader reader;
        reader.init(job.p, job.payload);
        for (size_t j = 0; j < bits.size(); j++)
        {
          require(reader.read(q[j]) == bits[j], "decode mismatch");
        }
        reader.finish();
      }
      auto duration = 1e9 * (std::clock() - start) / CLOCKS_PER_SEC / (bits.size() * 3);
      if (r)
      {
        job.times.push_back(duration);
      }
    }
    std::reverse(jobs.begin(), jobs.end());
  }
  std::cout << "profile,n,median_ns,minimum_ns,maximum_ns\n";
  for (auto &job: jobs)
  {
    auto &t = job.times;
    std::sort(t.begin(), t.end());
    std::cout << job.p.id << "," << bits.size() << "," << (t[4] + t[5]) / 2 << "," << t.front() << "," << t.back()
              << "\n";
  }
}
