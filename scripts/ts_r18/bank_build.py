"""Measure all subsets of three already registered, same-syntax observations."""
from pathlib import Path
import shutil

from j_build import replace_once

HERE = Path(__file__).resolve().parent


def instrument(folder):
    lib = folder/'src/source/Lib'
    unit = lib/'CommonLib/Unit.h'
    unit.write_text(replace_once(unit.read_text(),'    unsigned edited=0;',
                                 '    unsigned edited=0;\n    uint8_t representative[3]{};'))
    metadata = lib/'EncoderLib/TsR18Selected.h'
    site = '  CHECK(s.owner!=0 && s.owner!=4,"Unexpected luma position");'
    text = replace_once(metadata.read_text(),site,site+'\n  TsR18Bank::collect(s,true);')
    metadata.write_text(replace_once(text,'#include <mutex>','#include <mutex>\n#include "TsR18Bank.h"'))
    shutil.copyfile(HERE/'bank.h',lib/'EncoderLib/TsR18Bank.h')
    path = folder/'selected_owner.h'
    site = '  TransformUnit::LumaTrial saved;'
    text = replace_once(path.read_text(),site,site+'''
  std::array<std::vector<TCoeff>,3> planes;
  std::array<Trial,3> savedTrials{};''')
    site = '    saved.edited|=unsigned(different)<<i;'
    text = replace_once(text,site,site+'''
    savedTrials[i]=trial;
    if (!different)
    {
      CHECK(!trial.same(parent),"Repeated Current levels had different native outputs");
    }
    else
    {
      const auto q=tu.getCoeffs(COMP_Y);
      planes[i].assign(q.buf,q.buf+q.area());
      saved.representative[i]=uint8_t(i+1);
      for (int k=0; k<i; ++k)
      {
        if (planes[k]!=planes[i]) { continue; }
        CHECK(!trial.same(savedTrials[k]),"Repeated candidate levels had different native outputs");
        saved.representative[i]=saved.representative[k];
        break;
      }
    }''')
    site = '  tu.tsLumaTrial=saved;'
    path.write_text(replace_once(text,site,site+'\n  TsR18Bank::collect(saved,false);'))
    main = folder/'src/source/App/EncoderApp/encmain.cpp'
    site = '  TsFixedPrediction::announce();'
    main.write_text(replace_once(main.read_text(),site,site+'''
  std::printf("TS R18 subsets=v1; commit=current; masks=1..7\\n");'''))
