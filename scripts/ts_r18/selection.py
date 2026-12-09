"""Add TU-owned, fixed-size observation data to a private Current encoder."""
from pathlib import Path
import shutil

from j_build import replace_once

HERE = Path(__file__).resolve().parent


def instrument(folder):
    common = folder / 'src/source/Lib/CommonLib'
    encoder = common.parent/'EncoderLib'
    unit = common/'Unit.h'
    site = '  std::array<int,MAX_NUM_TBLOCKS> tsR9EditPos{};'
    unit.write_text(replace_once(unit.read_text(), site, site+'''
  struct LumaTrial
  {
    uint64_t key=0, rate[4]{};
    double prior=0, cost[4]{};
    int owner=-1;
    unsigned edited=0;
  } tsLumaTrial;'''))
    unit = common/'Unit.cpp'
    text = unit.read_text()
    start = '  tsR9EditKind.fill(0); tsR9EditPos.fill(-1);'
    text = replace_once(text,start,start+'\n  tsLumaTrial={};')
    copy = 'tsR9EditKind[i]=other.tsR9EditKind[i]; tsR9EditPos[i]=other.tsR9EditPos[i];'
    if text.count(copy) != 2:
        raise ValueError('both whole and component-local copies required')
    unit.write_text(text.replace(copy,copy+'\n    if (i==COMP_Y) { tsLumaTrial=other.tsLumaTrial; }'))
    quant = common/'TrQuant.cpp'
    reset = '  tu.tsR9EditKind[compID]=0; tu.tsR9EditPos[compID]=-1;'
    quant.write_text(replace_once(quant.read_text(),reset,reset+'\n  if (compID==COMP_Y) { tu.tsLumaTrial={}; }'))
    shutil.copyfile(HERE/'selected.h',encoder/'TsR18Selected.h')
    owner = (HERE.parent/'ts_r17/j_probe.h').read_text()
    owner = replace_once(owner,'#include <mutex>','#include <mutex>\n#include "TsR18Selected.h"')
    parent = '  const Trial parent=run(1);'
    owner = replace_once(owner,parent,parent+'''
  TransformUnit::LumaTrial saved;
  saved.prior=previous;
  saved.owner=owner;
  saved.cost[0]=parent.cost;
  saved.rate[0]=parent.frac;''')
    add = '    stats().add(tu,comp,owner,i,parent,trial,previous,!sameQ());'
    owner = replace_once(owner,add,'''    const bool different=!sameQ();
    stats().add(tu,comp,owner,i,parent,trial,previous,different);
    saved.cost[i+1]=trial.cost;
    saved.rate[i+1]=trial.frac;
    saved.edited|=unsigned(different)<<i;''')
    end = '  CHECK(check && expected!=fingerprint(tu,first,last,estimator),"Current context or pixel replay mismatch");'
    owner = replace_once(owner,end,end+'''
  CHECK(comp!=COMP_Y || joint || mode()!=1,"Unexpected selected-trial owner");
  saved.key=TsR18Selected::key(tu);
  tu.tsLumaTrial=saved;''')
    (folder/'selected_owner.h').write_text(owner)
    writer = encoder/'CABACWriter.cpp'
    call = 'void CABACWriter::residual_codingTS(const TransformUnit &tu, CompID compID)\n{'
    writer.write_text(replace_once(writer.read_text(),call,'#include "TsR18Selected.h"\n'+call+'''
  if (isEncoding() && compID==COMP_Y && tu.cu->getBdpcmMode(compID)==BdpcmMode::NONE)
  {
    TsR18Selected::record(tu);
  }'''))
    main = folder/'src/source/App/EncoderApp/encmain.cpp'
    site = '  TsFixedPrediction::announce();'
    main.write_text(replace_once(main.read_text(),site,site+'''
  std::printf("TS R18 selected-Y=v1; source=Current; stats=final-writer\\n");'''))
