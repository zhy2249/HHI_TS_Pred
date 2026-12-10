"""Wire the line intervention into the frozen luma diagnostic, after its initial sweep."""
from pathlib import Path
import shutil
from j_build import replace_once

HERE=Path(__file__).resolve().parent
ARMS=('r18_children','r18_stationary','r18_line')


def extend(folder):
    path=folder/'src/source/Lib/CommonLib/TsR18Lattice.h'
    shutil.copyfile(HERE/'line.h',path.with_name('TsR18Line.h'))
    src=replace_once(path.read_text(),'inline int method()', 'inline int lineArm()')
    site='struct CutoffSink'
    src=replace_once(src,site,'inline int method() { return lineArm() ? 3 : 0; }\n\n'+site)
    src=replace_once(src,'inline void witness(const Grid &g,','''#include "TsR18Line.h"

inline void witness(const Search &trial, const Grid &g,''')
    src=replace_once(src,'const int category = comparisonFlags ? 2 : (comparisonSwaps ? 1 : 0);',
                         'const int category = trial.saving ? 2 : (trial.passes ? 1 : 0);')
    src=replace_once(src,'int(inverse[2][p]),int(g.q[p]));','int(inverse[2][p]),int(trial.initial[p]));')
    marker='  std::printf("\\n");'
    src=replace_once(src,marker,marker+'''
  std::printf("@R18D %d %d %" PRId64,trial.passes,trial.bestLine,trial.saving);
  for (int p=0; p<n; ++p) { std::printf(" %d %d",int(trial.stable[p]),int(g.q[p])); }
  std::printf("\\n");''')
    call='  witness(g,qp,entry,inverse,after-before);'
    src=replace_once(src,call,'''  if (lineArm()>1)
  {
    Search trial{g,entry,inverse,selected,0,-1,0,{},{},{}};
    trial.solve(after);
    if (lineArm()==3) { witness(trial,g,qp,entry,inverse,after-before); }
  }''')
    path.write_text(src)
    main=folder/'src/source/App/EncoderApp/encmain.cpp'
    site='  TsFixedPrediction::announce();'
    if 'TS R18 line-J=v1' in main.read_text():
        return
    main.write_text(replace_once(main.read_text(),site,site+'''
  std::printf("TS R18 line-J=v1; commit=current; collect=3,4,5\\n");'''))
