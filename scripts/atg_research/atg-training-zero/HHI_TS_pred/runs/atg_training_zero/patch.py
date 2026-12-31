from trees import *
import zipfile
tool=H/'source/App/CabacModelTraining'
v=zipfile.ZipFile(B/'atg-training/CabacModelTraining-HHI.zip')
def patch(f,*edits):
 p=tool/f
 x=v.read('HHI/'+str(p.relative_to(H))).decode()
 for old,new in edits:
    assert x.count(old)==1,(f,old)
    x=x.replace(old,new)
 synced(p,x)
patch('CMakeLists.txt',('main.cpp Model.cpp Training.cpp Trace.cpp','main.cpp Model.cpp Training.cpp Trace.cpp Zero.cpp'))
patch('Training.h',('  bool requireValid = false;', '''  bool requireValid = false;
  bool cold = false;
  double smooth = 6;
  unsigned integerPasses = 1;'''),('const Model *initial = nullptr);','''const Model *initial = nullptr, bool ignoreSeed = false);
void keepIfBetter(const std::vector<Sample> &samples, unsigned group, Scores &current,
                  const Scores &attempt, const char *stage);'''))
patch('Training.cpp',('const Model *initial)\n{','const Model *initial, bool ignoreSeed)\n{'),('    require(s.seed == tag ||','    require(ignoreSeed || s.seed == tag ||'),('if (s.seed != tag)','if (!ignoreSeed && s.seed != tag)'),('model.weights(group), group, s.seed == tag','model.weights(group), group, !ignoreSeed && s.seed == tag'),('<< " seed_rows=verified\\n";','<< (ignoreSeed ? " seed_rows=ignored-zero\\n" : " seed_rows=verified\\n");'),
('void fit(const std::vector', '''void keepIfBetter(const std::vector<Sample> &samples, unsigned group, Scores &current,
                  const Scores &attempt, const char *stage)
{
  const auto before = trainingCost(samples, current, group, nullptr);
  const auto after = trainingCost(samples, attempt, group, nullptr);
  const bool keep = after.bits < before.bits && after.bytes <= before.bytes;
  if (keep) current = attempt;
  std::cout << "stage=" << stage << " accepted=" << keep << " shifts=" << before.bits << " -> "
            << after.bits << " bytes=" << before.bytes << " -> " << after.bytes << '\\n';
}

void fit(const std::vector'''))
patch('main.cpp',('#include "Training.h"','#include "Training.h"\n#include "Zero.h"\n#include <algorithm>'),('CabacModelTraining v1   ','CabacModelTraining Z1   '),('    "  inspect','''    "  zero      --group 1|2|3 --out NEW.inl [--initial FILE]\\n"
    "  fit       --from-zero --group 1|2|3 --manifest SET.tsv --out NEW.inl [--initial FILE]\\n"
    "            [--passes 6] [--ridge 12] [--smooth 6] [--integer-passes 1] [--require-valid]\\n"
    "  inspect'''),('const bool write = train || action == "export";','const bool zero = action == "zero";\n  const bool write = train || zero || action == "export";'),('    if (train && key == "--require-valid")','''    if (train && key == "--from-zero") { config.cold = true; continue; }
    if (train && key == "--require-valid")'''),('else if (withData && key == "--group")','else if ((withData || zero) && key == "--group")'),('    else if (train && key == "--ridge")','''    else if (train && key == "--integer-passes") config.integerPasses = number(v);
    else if (train && key == "--smooth")
    {
      size_t n = 0;
      config.smooth = std::stod(v, &n);
      require(n == v.size() && std::isfinite(config.smooth) && config.smooth >= 0 && config.smooth <= 1e6,
              "invalid smoothness");
    }
    else if (train && key == "--ridge")'''),('  Model model = source.empty()', '''  if (config.cold)
  {
    require(!seen.count("--min-count") && !seen.count("--max-updates"), "fine-tune options in zero mode");
    if (!seen.count("--ridge")) config.ridge = 12.0;
    if (!seen.count("--passes")) config.passes = 6;
    require(config.ridge >= 1e-6 && config.integerPasses <= 8, "zero mode needs positive ridge and 0..8 integer passes");
  }
  else require(!seen.count("--smooth") && !seen.count("--integer-passes"), "option requires --from-zero");
  Model model = source.empty()'''),('  std::cout << std::setprecision(12) << "CabacModelTraining v1 schema="','''  if (zero || config.cold)
  {
    require(config.group >= 1 && config.group <= 3, "zero mode needs --group 1..3");
    model.weights(config.group) = neutralWeights(config.group);
  }
  std::cout << std::setprecision(12) << "CabacModelTraining Z1 schema="'''),('    const double before = evaluate(samples, model, config.group, !train);','''    if (config.cold)
      std::sort(samples.begin(), samples.end(), [](const Sample &a, const Sample &b){ return a.input < b.input; });
    const double before = evaluate(samples, model, config.group, !train, nullptr, config.cold);'''),('    const auto samples = manifest','    auto samples = manifest'),('      fit(samples, model, config);','      if (config.cold) fitZero(samples, model, config);\n      else fit(samples, model, config);'),('evaluate(samples, model, config.group, false, &initial);','evaluate(samples, model, config.group, false, &initial, config.cold);'))
