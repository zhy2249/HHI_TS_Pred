from trees import *
T=H/'source/App/CabacModelTraining'
def update(f,old,new):
 p=T/f;s=p.read_text();assert s.count(old)==1,old;synced(p,s.replace(old,new))
update('Training.h','double smooth = 6;','double smooth = 180;')
update('Zero.h','void fitZero(','''void balance(std::vector<Sample> &samples, unsigned group);
void fitZero(''')
update('Zero.cpp','#include <numeric>','#include <numeric>\n#include <map>')
update('Zero.cpp','void fitZero(const std::vector<Sample>', '''void balance(std::vector<Sample> &samples, unsigned group)
{
  struct Count final : Visitor
  {
    uint64_t n = 0;
    void start() override {}
    void align() override {}
    void nonterminal() override {}
    void finish(uint64_t, unsigned) override {}
    void regular(const Bin &b) override { n += b.size != 0; }
  };
  std::map<std::string,double> masses;
  double total = 0;
  for (auto &s : samples)
  {
    if (s.split != "train") continue;
    Count active;
    visit(s,group,active);
    require(active.n > 0, "no applicable bins for label balancing: " + s.path.string());
    total += double(active.n);
    s.weight *= std::clamp(std::sqrt(400000.0 / double(active.n)), 0.4, 3.0);
    masses[s.label] += s.weight * double(active.n);
  }
  for (auto &s : samples)
  {
    if (s.split != "train") continue;
    const double denom = masses.at(s.label) * double(masses.size());
    require(denom > 0 && std::isfinite(denom), "invalid label mass");
    s.weight = (s.weight * total) / denom;
    require(s.weight > 0 && std::isfinite(s.weight), "invalid balanced weight");
    std::cout << "label=" << s.label << " weight=" << s.weight << " trace=" << s.path.string() << '\\n';
  }
}

void fitZero(const std::vector<Sample>''')
update('main.cpp','[--ridge 12] [--smooth 6] [--integer-passes 1] [--require-valid]','[--ridge 2] [--smooth 180] [--integer-passes 1] [--balance-labels] [--require-valid]')
update('main.cpp','    if (train && key == "--from-zero")','    if (train && key == "--balance-labels") continue;\n    if (train && key == "--from-zero")')
update('main.cpp','config.ridge = 12.0;', 'config.ridge = 2.0;')
update('main.cpp','else require(!seen.count("--smooth") && !seen.count("--integer-passes"),','else require(!seen.count("--balance-labels") && !seen.count("--smooth") && !seen.count("--integer-passes"),')
update('main.cpp','    const double before = evaluate','    if (seen.count("--balance-labels")) balance(samples, config.group);\n    const double before = evaluate')
update('Training.h','              const Model *initial','                const Model *initial')
update('Training.cpp','              const Model *initial','                const Model *initial')
