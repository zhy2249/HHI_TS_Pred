#pragma once
#include "CommonLib/TsR19Trial.h"
#if JVET_BJUT_TS_R19_MASK
#include "TsR8Search.h"
#include "TsR19Audit.h"
#include <cmath>

namespace TsR19
{
// Each call below is an original IntraSearch or InterSearch owner evaluation.
// The caller resets its lambda and scalar outputs at every invocation.
template<class Evaluate>
void search(TransformUnit &tu, CABACWriter &estimator, int owner, double prior,
            double scale, const Evaluate &evaluate)
{
  const auto &config = options();
  if (tu.noResidual || tu.cu->getBdpcmMode(COMP_Y) != BdpcmMode::NONE ||
      tu.cs->slice->m_tsResidualCodingDisabledFlag || estimator.isEncoding() || estimator.getBinBuffer() ||
      !(scale > 0 && scale <= 8192) || !std::isfinite(prior) || prior < 0)
  {
    evaluate();
    return;
  }

  TsFixedPrediction::R8SearchEntry entry(tu, COMP_Y, COMP_Y);
  const Ctx initialContext(estimator.getCtx());
  const unsigned baseLevel = estimator.getCtx().getBaseLevel();
  auto &counter = estimator.trialEstimator();
  const auto initialCounter = counter.trialState();
  Trial trial{&tu, scale, config.mask, {}};

  const auto run = [&]() {
    TrialScope scope(trial);
    return evaluate();
  };
  const double parent = run();
  CHECK(!std::isfinite(parent) || parent < 0, "Invalid Current transform score");
  const bool checkReplay = config.report && !trial.candidates.empty();
  const uint64_t parentSignature = checkReplay ? signature(tu) : 0;
  trial.collect = false;
  const auto replay = [&](const Candidate *candidate) {
    entry.restore(tu);
    estimator.getCtx() = initialContext;
    estimator.getCtx().setBaseLevel(baseLevel);
    counter.restoreTrialState(initialCounter);
    trial.inject = candidate;
    trial.visited = false;
    const double cost = run();
    CHECK((candidate && !trial.visited) || !std::isfinite(cost) || cost < 0, "Invalid R19 transform replay");
    return cost;
  };

  const double incumbent = std::min(prior, parent);
  double best = incumbent;
  const Candidate *winner = nullptr;
  const Candidate *last = nullptr;
  std::array<double, 4> prices{parent, parent, parent, parent};
  for (const Candidate &candidate : trial.candidates)
  {
    const double price = replay(&candidate);
    prices[candidate.role] = price;
    last = &candidate;
    if (price < best)
    {
      best = price;
      winner = &candidate;
    }
  }

  // The caller will compare the final TS cost to 'prior'. If none of our
  // alternatives beats that prior as well as Current, leave the original TS
  // and all its native outputs in place. Shadow always follows that path.
  const Candidate *commit = config.shadow ? nullptr : winner;
  if (last != commit)
  {
    const double repeated = replay(commit);
    CHECK(repeated != (commit ? best : parent), "Chosen R19 score changed on replay");
    CHECK(!commit && checkReplay && signature(tu) != parentSignature, "Current levels changed on replay");
  }
  if (config.report)
  {
    auto &offer = tu.tsR19Offer;
    offer.key = signature(tu);
    offer.incumbent = incumbent;
    offer.best = best;
    offer.owner = owner;
    offer.winner = winner ? winner->role : 0;
    offer.alternatives = unsigned(trial.candidates.size());
    audit().add(tu, false);
    if (config.trace && incumbent < MAX_DOUBLE / 4)
    {
      for (unsigned i = 1; i <= 3; ++i) { prices[i] = prices[trial.representative[i - 1]]; }
      audit().witness(owner, trial.mask, prior, prices, trial.representative, offer.winner, incumbent - best);
    }
  }
}
}
#endif
