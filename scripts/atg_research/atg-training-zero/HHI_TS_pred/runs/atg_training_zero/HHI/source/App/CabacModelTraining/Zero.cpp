#include "Zero.h"
#include <algorithm>
#include <cmath>
#include <cstring>
#include <iostream>
#include <limits>
#include <numeric>
#include <map>
#include <iomanip>
#include <sstream>
#include <utility>

namespace cabacmodel {
namespace {
struct Segment
{
  unsigned first;
  unsigned target;
  const char *steps;
};
#include "ZeroLayout.inc"

struct Layout
{
  std::vector<unsigned> scale;
  std::vector<Segment> segments;
  explicit Layout(unsigned g) : scale(tables(g), 1)
  {
    if (g == 2) segments.assign(std::begin(group2), std::end(group2));
    if (g == 3) segments.assign(std::begin(group3), std::end(group3));
    unsigned j = 0;
    for (const auto &b : segments)
    {
      require(j == b.first, "invalid packing segment");
      for (const char *s = b.steps; *s; ++s, ++j)
      {
        const unsigned step = unsigned(*s - '0');
        require(packed(g, j) && legalScale(g, j, step), "invalid fixed step");
        scale[j] = step;
      }
    }
    require(j == (g == 1 ? 0u : g == 2 ? 286u : 292u), "incomplete packed layout");
  }
};

// Gauge choice for an additive table: shifting all its cells by the same
// integer can be compensated by another table with a common activation.
// Find the least clipping loss subject to sum(step[j] * zero[j]) = target.
// At initialization, equal loss is resolved in favour of central nibbles.
using Row = std::array<double, 64>;
using Matrix = std::vector<Row>;
std::vector<int> offsets(const Layout &layout, const Matrix *values, const Matrix *information, double tick)
{
  std::vector<int> result(layout.scale.size(), 0);
  for (const auto &b : layout.segments)
  {
    const size_t length = std::strlen(b.steps);
    const double inf = std::numeric_limits<double>::infinity();
    std::vector<double> cost(b.target + 1, inf), next(cost);
    std::vector<std::vector<int>> from(length, std::vector<int>(cost.size(), -1));
    cost[0] = 0;
    for (size_t i = 0; i < length; ++i)
    {
      const size_t j = b.first + i;
      const unsigned step = layout.scale[j];
      std::fill(next.begin(), next.end(), inf);
      for (unsigned z = 0; z < 16; ++z)
      {
        double price = 1e-9 * (2.0*z - 15) * (2.0*z - 15);
        if (values)
        {
          const double scale = tick * step;
          for (int u = 0; u < 64; ++u)
          {
            const double v = (*values)[j][u];
            const double d = v - std::clamp(v, -double(z)*scale, (15.0-z)*scale);
            price += d*d * (1 + (*information)[j][u]);
          }
        }
        for (unsigned r = step*z; r <= b.target; ++r)
        {
          const double proposal = cost[r - step*z] + price;
          if (proposal < next[r])
          {
            next[r] = proposal;
            from[i][r] = int(z);
          }
        }
      }
      cost.swap(next);
    }
    unsigned residual = b.target;
    for (size_t i = length; i-- > 0;)
    {
      const int z = from[i][residual];
      require(z >= 0, "fixed intercept has no exact neutral representation");
      result[b.first + i] = z;
      residual -= layout.scale[b.first+i] * unsigned(z);
    }
    require(!residual, "unbalanced neutral segment");
  }
  return result;
}

struct Example
{
  double sum, weight;
  unsigned raw, y;
};
struct Family
{
  std::vector<Example> samples;
  std::vector<std::vector<uint8_t>> addresses;
};

// The collector supplies actual QP-dependent prefixes. Never feed its
// stored requested probability into optimization, including for W1.
struct Load final : Visitor
{
  const Layout &layout;
  const Scores &zero;
  std::vector<Family> family;
  std::vector<int> owner;
  double weight = 0;
  uint64_t terms = 0, bins = 0;
  Load(const Layout &l, const Scores &z)
    : layout(l), zero(z), family(l.scale.size()), owner(l.scale.size(), -1) {}
  void start() override {}
  void align() override {}
  void nonterminal() override {}
  void finish(uint64_t, unsigned) override {}
  void regular(const Bin &b) override
  {
    if (!b.size) return;
    const unsigned first = b.hits[0].index / 64;
    Family &f = family.at(first);
    const size_t n = f.samples.size();
    if (b.size > f.addresses.size())
    {
      const size_t previous = f.addresses.size();
      f.addresses.resize(b.size);
      for (size_t j = previous; j < f.addresses.size(); ++j) f.addresses[j].resize(n, 255);
    }
    int sum = b.bias;
    for (unsigned j = 0; j < b.size; ++j)
    {
      const Hit h = b.hits[j];
      const unsigned table = h.index / 64;
      if (table != first+j || (owner[table] >= 0 && owner[table] != int(first)) ||
          h.scale != layout.scale[table])
        throw std::runtime_error("unsupported table path or scale");
      owner[table] = int(first);
      sum += int(h.scale) * zero[h.index];
      f.addresses[j].push_back(uint8_t(h.index % 64));
    }
    if (sum != 0) throw std::runtime_error("neutral score check failed");
    for (size_t j = b.size; j < f.addresses.size(); ++j) f.addresses[j].push_back(255);
    f.samples.push_back({0,weight,b.raw,b.truth});
    ++bins;
    terms += b.size;
  }
};

// Solve a regularized 64-cell Newton step. Hamming neighbours share five
// of the six tested conditions. The diagonal anchor makes the system SPD.
Row solve(const Row &h, const Row &rhs, double ridge, double smooth)
{
  double factor[64][64]{};
  Row v{}, out{};
  for (int i = 0; i < 64; ++i)
  {
    for (int j = 0; j <= i; ++j)
    {
      const int d = i ^ j;
      double a = i == j ? h[i]+ridge+6*smooth : ((d & (d-1)) == 0 ? -smooth : 0.0);
      for (int k = 0; k < j; ++k) a -= factor[i][k] * factor[j][k];
      if (i == j)
      {
        require(a > 0 && std::isfinite(a), "singular training step");
        factor[i][j] = std::sqrt(a);
      }
      else factor[i][j] = a / factor[j][j];
    }
    double x = rhs[i];
    for (int j = 0; j < i; ++j) x -= factor[i][j]*v[j];
    v[i] = x / factor[i][i];
  }
  for (int i = 63; i >= 0; --i)
  {
    double x = v[i];
    for (int j = i+1; j < 64; ++j) x -= factor[j][i]*out[j];
    out[i] = x / factor[i][i];
  }
  return out;
}

struct ColdSolver
{
  const Settings &cfg;
  const Layout &layout;
  Load &data;
  const double tick;
  Matrix value, information;
  std::vector<int> center;
  std::array<double,512> odds{};
  ColdSolver(const Settings &c, const Layout &l, Load &d)
    : cfg(c), layout(l), data(d), tick(c.group == 2 ? 1.0/64 : std::log(2.)/(c.group == 1 ? 16 : 64)),
      value(l.scale.size()), information(l.scale.size())
  {
    for (unsigned r = 0; r < 512; ++r) odds[r] = (1023.0-2*r) / (1.0+2*r);
  }
  int quantize(unsigned j, double x) const
  {
    const int v = int(std::round(x / (tick*layout.scale[j]))) + center[j];
    return packed(cfg.group,j) ? std::clamp(v,0,15) : std::clamp(v,-128,127);
  }
  void set(unsigned j, Row proposed)
  {
    Row diff{};
    for (unsigned k = 0; k < 64; ++k) diff[k] = proposed[k] - value[j][k];
    value[j] = proposed;
    auto &f = data.family[unsigned(data.owner[j])];
    const auto &col = f.addresses[j-unsigned(data.owner[j])];
    for (size_t i = 0; i < col.size(); ++i)
      if (col[i] != 255) f.samples[i].sum += diff[col[i]];
  }
  void update(unsigned j, bool integral)
  {
    auto &f = data.family[unsigned(data.owner[j])];
    const auto &col = f.addresses[j-unsigned(data.owner[j])];
    Row rhs{}, h{};
    for (size_t i = 0; i < col.size(); ++i)
    {
      const int cell = col[i];
      if (cell == 255) continue;
      const auto &e = f.samples[i];
      const double p = 1.0 / (1.0 + odds[e.raw]*std::exp(-e.sum));
      const double w = p*(1-p)*e.weight;
      rhs[cell] += (e.y-p)*e.weight + w*value[j][cell];
      h[cell] += w;
    }
    information[j] = h;
    Row proposed = solve(h,rhs,cfg.ridge,cfg.smooth);
    for (unsigned k = 0; k < 64; ++k)
    {
      const double old = value[j][k];
      proposed[k] = old + std::clamp(proposed[k]-old,-0.75,0.75);
      if (integral) proposed[k] = (quantize(j,proposed[k])-center[j])*tick*layout.scale[j];
    }
    set(j,proposed);
  }
  void sweep(unsigned pass, bool integral)
  {
    const unsigned n = unsigned(value.size());
    for (unsigned k = 0; k < n; ++k)
    {
      const unsigned j = pass%2 ? n-1-k : k;
      if (data.owner[j] >= 0) update(j,integral);
    }
  }
  Scores project()
  {
    center = offsets(layout,&value,&information,tick);
    Scores result(64*value.size());
    for (unsigned j = 0; j < value.size(); ++j)
    {
      Row integer{};
      for (unsigned k = 0; k < 64; ++k)
      {
        const int level = quantize(j,value[j][k]);
        integer[k] = (level-center[j])*tick*layout.scale[j];
        result[64*j+k] = int16_t(level);
      }
      if (data.owner[j] >= 0) set(j,integer);
    }
    return result;
  }
  Scores rounded() const
  {
    Scores result(64*value.size());
    for (unsigned j = 0; j < value.size(); ++j)
      for (unsigned k = 0; k < 64; ++k)
        result[64*j+k] = int16_t(quantize(j,value[j][k]));
    return result;
  }
};
} // namespace

Scores neutralWeights(unsigned group)
{
  Layout layout(group);
  const auto code = offsets(layout,nullptr,nullptr,0);
  Scores w(64*code.size());
  for (size_t i = 0; i < w.size(); ++i) w[i] = int16_t(code[i/64]);
  return w;
}

void balance(std::vector<Sample> &samples, unsigned group)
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
    // Canonicalize once at the TSV interchange precision. Otherwise the
    // last bits lost on export can break ties in the discrete packing DP.
    std::ostringstream canonical;
    canonical << std::setprecision(14) << ((s.weight * total) / denom);
    s.weight = std::stod(canonical.str());
    require(s.weight > 0 && std::isfinite(s.weight), "invalid balanced weight");
    std::cout << "label=" << s.label << " weight=" << s.weight << " trace=" << s.path.string() << '\n';
  }
}

void fitZero(const std::vector<Sample> &samples, Model &model, const Settings &cfg)
{
  const auto g = cfg.group;
  const Layout layout(g);
  auto &w = model.weights(g);
  require(w == neutralWeights(g), "cold fit must start with neutral tables");
  Load train(layout,w);
  for (const auto &s : samples)
  {
    if (s.split != "train") continue;
    train.weight = s.weight;
    visit(s,g,train);
  }
  require(train.bins > 0, "no active train bins for this group");
  std::cout << "zero_checked=" << train.bins << " hits=" << train.terms
            << " ridge=" << cfg.ridge << " smooth=" << cfg.smooth << '\n';
  if (!cfg.passes) return;
  ColdSolver solver(cfg,layout,train);
  for (unsigned p = 0; p < cfg.passes; ++p) solver.sweep(p,false);
  auto candidate = solver.project();
  keepIfBetter(samples,g,w,candidate,"rounded");
  for (unsigned p = 0; p < cfg.integerPasses; ++p)
  {
    solver.sweep(cfg.passes+p,true);
    candidate = solver.rounded();
    keepIfBetter(samples,g,w,candidate,"integer");
  }
}
} // namespace cabacmodel
