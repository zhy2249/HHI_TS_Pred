from core import *
f=(lab/'Zero.cpp').read_text()
f=replace(f,'struct ColdSolver\n{','''static unsigned keep[354]{};
struct ColdSolver
{''')
f=replace(f,'    information[j] = h;\n    Row proposed = solve(h,rhs,cfg.ridge,cfg.smooth);','''    // Restrict the original 64-cell objective to the subspace that
    // is constant on addresses differing only in masked bits.
    unsigned mask=keep[j]; Row sum{},sumh{};
    for(int u=0;u<64;u++){sum[u&mask]+=rhs[u];sumh[u&mask]+=h[u];}
    const int mult=64>>__builtin_popcount(mask);
    for(int u=0;u<64;u++){rhs[u]=sum[u&mask]/mult;h[u]=sumh[u&mask]/mult;}
    information[j] = h;
    Row proposed = solve(h,rhs,cfg.ridge,cfg.smooth);
    for(int u=0;u<64;u++)proposed[u]=proposed[u&mask];''')
f=replace(f,'struct Load final : Visitor','struct Load : Visitor')
f=replace(f,'struct Example\n{','struct Example\n{')
f=replace(f,'    for (unsigned k = 0; k < 64; ++k)\n    {\n      const double old = value[j][k];','    for (unsigned k = 0; k < 64; ++k)\n    {\n      const double old = value[j][k];')
f=f[:f.index('void fitZero(')]+'} // namespace cabacmodel\n'
put(lab/'ma_solver.inc',f)
s=(lab/'Training.cpp').read_text()
put(lab/'ma_cost.inc',s[s.index('struct Range'):s.index('// Individual moves')])

