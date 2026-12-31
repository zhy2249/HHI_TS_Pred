from common import *
O=wt/'atg-e101/HHI_TS_pred/runs/atg_e101_20261218/versions/E2/HHI/source/Lib/CommonLib/E101'
def generate():
    struct=(O/'State.h').read_text().split('namespace e101 {')[1].split('inline uint16_t clip')[0]
    node=(O/'Node.h').read_text().split('namespace e101 {')[1].split('} // namespace e101')[0]
    taps=(wt/'atg-e104/HHI_TS_pred/scripts/atg_e104/taps.inc').read_text()
    node=node[:node.index('inline void contact(')]+taps+node[node.index('inline void readNeighbours('):].replace('contact(e,','taps(e,')
    met=(O/'Observation.h').read_text().split('template<class State>')[1].split('template<class State,class Prob>')[0]
    spec=(wt/'atg-e11/HHI_TS_pred/scripts/atg_e11/E11Spectrum.h').read_text()
    h='''#pragma once
#include "engine.h"
#include "CommonLib/UnitTools.h"
#include "CommonLib/CodingStructure.h"
#include "CommonLib/ContextModelling.h"
'''+spec.replace('#pragma once','')+'''
namespace tq2::obs {
'''+struct+'''
struct State{View a{};Evidence evidence{};unsigned node=0;};
'''+node+'''
'''+met+'''
}
'''
    (R/'observer.h').write_text(h.replace("e101::bits","bits"))
if __name__=='__main__':generate()
