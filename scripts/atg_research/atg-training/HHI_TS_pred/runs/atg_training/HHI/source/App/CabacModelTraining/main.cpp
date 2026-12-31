#include "Training.h"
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
    "CabacModelTraining v1   (integer fitting with fixed E10 addresses)\n"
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
  const bool write = train || action == "export";
  require(withData || write || action == "inspect", "unknown subcommand: " + action);
  Settings config;
  fs::path source, set, dest;
  std::set<std::string> seen;
  for (int i = 2; i < argc; ++i)
  {
    const std::string key = argv[i];
    require(seen.insert(key).second, "duplicate option: " + key);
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
    else if (withData && key == "--group") config.group = number(v);
    else if (train && key == "--passes") config.passes = number(v);
    else if (train && key == "--max-updates")
    {
      config.maxUpdates = number(v);
      require(config.maxUpdates > 0, "max-updates must be positive");
    }
    else if (train && key == "--min-count") config.minCount = number(v);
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
  Model model = source.empty() ? Model{} : Model::read(source);
  std::cout << std::setprecision(12) << "CabacModelTraining v1 schema=" << hexId(schema) << '\n';
  describe(model);
  if (withData)
  {
    require(config.group >= 1 && config.group <= 3 && !set.empty(), "need --group 1..3 and --manifest");
    const auto samples = manifest(set, config.group);
    const double before = evaluate(samples, model, config.group, !train);
    require(!config.requireValid || before > 0, "--require-valid needs a valid split");
    if (train)
    {
      const Model initial = model;
      fit(samples, model, config);
      for (unsigned g = 1; g <= 3; ++g)
        require(g == config.group || model.weights(g) == initial.weights(g), "unselected weights changed");
      std::cout << "result\n";
      describe(model);
      const double after = evaluate(samples, model, config.group, false, &initial);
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
