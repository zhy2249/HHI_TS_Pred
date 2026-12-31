#include "Training.h"
#include "Zero.h"
#include <algorithm>
#include <charconv>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <set>
#include <string>

namespace {
using namespace cabacmodel;
void help()
{
  std::cout <<
    "CabacModelTraining Z1   (integer fitting with fixed E10 addresses)\n"
    "  zero      --group 1|2|3 --out NEW.inl [--initial FILE]\n"
    "  fit       --from-zero --group 1|2|3 --manifest SET.tsv --out NEW.inl [--initial FILE]\n"
    "            [--passes 6] [--ridge 2] [--smooth 180] [--integer-passes 1] [--balance-labels] [--require-valid]\n"
    "  inspect   [--initial E10ModelWeights.inl]\n"
    "  export    --out NEW.inl [--initial FILE]\n"
    "  evaluate  --group 1|2|3 --manifest SET.tsv [--initial FILE]\n"
    "  fit       --group 1|2|3 --manifest SET.tsv --out NEW.inl [--initial FILE]\n"
    "            [--passes 2] [--min-count 16] [--ridge 0.02]\n"
    "            [--max-updates N] [--require-valid]\n"
    "Manifest columns (tabs): train|valid|test, label, weight, relative trace path.\n"
    "No existing output is overwritten. Only fit reads training rows for updates.\n";
}
unsigned number(const std::string &s)
{
  unsigned n = 0;
  const auto r = std::from_chars(s.data(), s.data()+s.size(), n);
  require(r.ec == std::errc{} && r.ptr == s.data()+s.size(), "invalid unsigned option: " + s);
  return n;
}
int execute(int argc, char **argv)
{
  if (argc <= 1) { help(); return 1; }
  const std::string action(argv[1]);
  if (action == "--help" || action == "-h") { help(); return 0; }
  const bool train = action == "fit", withData = train || action == "evaluate";
  const bool zero = action == "zero";
  const bool write = train || zero || action == "export";
  require(withData || write || action == "inspect", "unknown subcommand: " + action);
  Settings config;
  fs::path source, set, dest;
  std::set<std::string> seen;
  for (int i = 2; i < argc; ++i)
  {
    const std::string key = argv[i];
    require(seen.insert(key).second, "duplicate option: " + key);
    if (train && key == "--balance-labels") continue;
    if (train && key == "--from-zero") { config.cold = true; continue; }
    if (train && key == "--require-valid")
    {
      config.requireValid = true;
      continue;
    }
    require(i + 1 < argc && *argv[i+1], "missing value: " + key);
    const std::string v = argv[++i];
    if (key == "--initial") source = v;
    else if (write && key == "--out") dest = v;
    else if (withData && key == "--manifest") set = v;
    else if ((withData || zero) && key == "--group") config.group = number(v);
    else if (train && key == "--passes") config.passes = number(v);
    else if (train && key == "--max-updates")
    {
      config.maxUpdates = number(v);
      require(config.maxUpdates > 0, "max-updates must be positive");
    }
    else if (train && key == "--min-count") config.minCount = number(v);
    else if (train && key == "--integer-passes") config.integerPasses = number(v);
    else if (train && key == "--smooth")
    {
      size_t n = 0;
      config.smooth = std::stod(v, &n);
      require(n == v.size() && std::isfinite(config.smooth) && config.smooth >= 0 && config.smooth <= 1e6,
              "invalid smoothness");
    }
    else if (train && key == "--ridge")
    {
      size_t n = 0;
      config.ridge = std::stod(v, &n);
      require(n == v.size() && std::isfinite(config.ridge) && config.ridge >= 0 && config.ridge <= 1e6,
              "invalid ridge");
    }
    else throw std::runtime_error("unexpected option: " + key);
  }
  require(!write || (!dest.empty() && !fs::exists(dest)), "provide a new --out path");
  require(config.minCount > 0 && config.passes <= 100, "min-count must be positive, passes must be 0..100");
  if (config.cold)
  {
    require(!seen.count("--min-count") && !seen.count("--max-updates"), "fine-tune options in zero mode");
    if (!seen.count("--ridge")) config.ridge = 2.0;
    if (!seen.count("--passes")) config.passes = 6;
    require(config.ridge >= 1e-6 && config.integerPasses <= 8, "zero mode needs positive ridge and 0..8 integer passes");
  }
  else require(!seen.count("--balance-labels") && !seen.count("--smooth") && !seen.count("--integer-passes"), "option requires --from-zero");
  Model model = source.empty() ? Model{} : Model::read(source);
  if (zero || config.cold)
  {
    require(config.group >= 1 && config.group <= 3, "zero mode needs --group 1..3");
    model.weights(config.group) = neutralWeights(config.group);
  }
  std::cout << std::setprecision(14) << "CabacModelTraining Z1 schema=" << hexId(schema) << '\n';
  describe(model);
  if (withData)
  {
    require(config.group >= 1 && config.group <= 3 && !set.empty(), "need --group 1..3 and --manifest");
    auto samples = manifest(set, config.group);
    if (config.cold)
      std::sort(samples.begin(), samples.end(), [](const Sample &a, const Sample &b){ return a.input < b.input; });
    if (seen.count("--balance-labels")) balance(samples, config.group);
    const double before = evaluate(samples, model, config.group, !train, nullptr, config.cold);
    require(!config.requireValid || before > 0, "--require-valid needs a valid split");
    if (train)
    {
      const Model initial = model;
      if (config.cold) fitZero(samples, model, config);
      else fit(samples, model, config);
      for (unsigned g = 1; g <= 3; ++g)
        require(g == config.group || model.weights(g) == initial.weights(g), "unselected weights changed");
      std::cout << "result\n";
      describe(model);
      const double after = evaluate(samples, model, config.group, false, &initial, config.cold);
      if (after > before)
      {
        require(!config.requireValid, "validation payload increased, no weights exported");
        std::cerr << "Warning: validation payload increased. Check the candidate before installation.\n";
      }
    }
  }
  if (write)
  {
    model.save(dest);
    std::cout << "exported=" << dest.string() << '\n';
  }
  return 0;
}
} // namespace
int main(int argc, char **argv)
{
  try { return execute(argc, argv); }
  catch (const std::exception &e)
  {
    std::cerr << "CabacModelTraining: " << e.what() << '\n';
    return 1;
  }
}
