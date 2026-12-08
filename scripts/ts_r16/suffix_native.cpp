// Driver for the production prefix guard and debit arithmetic on recorded groups and choices.
#include "TsFixedPrediction.h"
#include "TsR16QuantBudget.h"
#include <cstdint>
#include <iostream>
#include <vector>

int main()
{
  using TsFixedPrediction::R16QuantBudget;
  char type;
  while (std::cin >> type)
  {
    if (type == 'p')
    {
      int pred, level, bins;
      if (!(std::cin >> pred >> level >> bins) || pred < 0 || level < 0 || bins < 0) { return 2; }
      const int rank=TsFixedPrediction::remap(level,pred);
      std::cout << "p " << rank << ' ' << R16QuantBudget::fullDebit(bins,rank) << '\n';
    }
    else if (type == 'g')
    {
      int estimated, actual, size;
      if (!(std::cin >> estimated >> actual >> size) || estimated<0 || actual<0 || size<1 || size>64) { return 2; }
      std::vector<int> ranks(size);
      bool significant=false;
      for (auto &rank : ranks)
      {
        if (!(std::cin >> rank) || rank<0) { return 2; }
        significant |= rank!=0;
      }
      const int entry=estimated;
      R16QuantBudget prefix(actual);
      prefix.beginGroup();
      bool seen=false;
      uint64_t mask=0;
      for (int i=0;i<size;++i)
      {
        if (significant && prefix.correctFull(estimated,size-i,seen)) { mask |= UINT64_C(1)<<i; }
        const int rank=ranks[i];
        const bool inferred=!seen && i+1==size;
        if (prefix.firstPassActive()) { prefix.accept(rank,inferred); }
        if (estimated>=4)
        {
          const int first=int(!inferred)+int(rank!=0)*(2+int(rank>1));
          estimated -= estimated>=8 ? R16QuantBudget::fullDebit(first,rank) : first;
        }
        seen |= rank!=0;
      }
      prefix.finishGroup(significant);
      std::cout << "g " << mask << ' ' << (significant ? estimated : entry) << '\n';
    }
    else { return 2; }
  }
  return std::cin.eof() ? 0 : 2;
}
