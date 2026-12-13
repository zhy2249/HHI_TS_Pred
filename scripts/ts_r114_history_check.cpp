// Differential test for the actual instance-local layer reset implementation.
#include "TsBracketHistory.h"
#include "TsTemporalEvidence.h"
#include <array>
#include <cassert>
#include <fstream>
#include <iostream>

int main(int argc,char **argv)
{
  if (argc!=2) return 2;
  std::ifstream stream(argv[1]);
  TsBracketHistory::History state;
  TsBracketHistory::Scores *active=nullptr;
  int layer=0,tid=0,rasl=0,enabled=0,rap=0,stsa=0;
  unsigned pictures=0,resets=0,events=0;
  int kind=0;
  while (stream>>kind)
  {
    if (kind==0)
    {
      state=TsBracketHistory::History{};
      active=nullptr;
    }
    else if (kind==1)
    {
      if (!(stream>>layer>>tid>>rasl>>enabled>>rap>>stsa)) return 3;
      active=state.begin(layer,tid,rasl,enabled,rap,stsa,true);
      if ((active!=nullptr)!=bool(enabled)) return 4;
      resets+=!tid || !enabled || rap || stsa;
      ++pictures;
    }
    else if (kind==2)
    {
      int d;
      int64_t before,b,c,after;
      if (!(stream>>d>>before>>b>>c>>after) || d<0 || d>1 || !active) return 5;
      // Simulate re-attaching at every CTU. Noninitial CTUs must never reset.
      if (active!=state.begin(layer,tid,rasl,enabled,rap,stsa,false)) return 6;
      auto &v=(*active)[d];
      if (v!=before) return 7;
      v=TsTemporalEvidence::advance(v,b-c);
      if (v!=after) return 8;
      ++events;
    }
    else return 9;
  }
  if (!stream.eof() || !events) return 10;
  std::cout<<"pictures="<<pictures<<" resets="<<resets<<" events="<<events<<"\n";
}
