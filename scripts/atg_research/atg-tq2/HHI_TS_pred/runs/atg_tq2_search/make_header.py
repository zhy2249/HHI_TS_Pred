from pathlib import Path
r=Path(__file__).resolve().parent
q=r.parent/'atg_tq2_dq/D1/HHI/source/Lib/CommonLib/DQBalance.h'
s=q.read_text()
p=s[s.index('inline int64_t floorRatio'):s.index('inline void reconstruct')]
out='#pragma once\n#include <cstdint>\n#include <stdexcept>\n#define CHECK(c,msg) do {if(c)throw std::runtime_error(msg);}while(0)\nnamespace tq2d {\n'+p+'}\n#undef CHECK\n'
(r/'allocation.h').write_text(out)
