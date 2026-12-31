"""Export frozen RP table for checking array layout. Never modifies the host source."""
from core import *
target=root/'rp';target.mkdir(exist_ok=True)
a=[];chunks0={}
for r in read(out/'operators.csv'):
 name=r['variant'];n=int(r['n']);k=int(r['k'])
 m=np.load(model/('graph0_3.npz'if name=='P1' else 'cold10_5.npz'))[f'm{n}'][k].astype('<i2')
 assert m.shape==(n,n)and hashlib.sha256(m.tobytes()).hexdigest()==r['sha']
 chunks0[name,n,k]=len(a);a+=m.ravel().tolist()
assert len(a)==5776
prefix='''#pragma once
#include <cstdint>
#include <cstddef>
// Numerical RP prototype. Call only after the host's eligibility and index checks.
// Matrices have frequency rows, sample columns, and constant scale 64*sqrt(n).
namespace tq16 {
enum class Atom { unchanged, inter3, intra0, intra5 };
constexpr Atom select(bool intra, int slot, int state) {
  if (!intra && slot == 3 && state == 1) return Atom::inter3;
  if (intra && slot == 0 && state == 1) return Atom::intra0;
  if (intra && slot == 5 && state == 2) return Atom::intra5;
  return Atom::unchanged;
}
// Levels in increasing grouped scan order. Signs do not affect the phase.
constexpr unsigned phase(const int* levels, std::size_t length) {
  unsigned s = 0;
  for (std::size_t j = 0; j < length; ++j) {
    s ^= (unsigned(levels[j]) & 1u) << (j & 1u);
  }
  return s;
}
inline constexpr std::int16_t weights[5776] = {
'''
for j in range(0,len(a),16):prefix+='  '+', '.join(map(str,a[j:j+16]))+',\n'
prefix+='''};
constexpr const std::int16_t* matrix(Atom id, int length, bool vertical) {
'''
for name,token,base in [('P1','inter3',1),('R20','intra0',0),('R25','intra5',10)]:
 prefix+=f'  if (id == Atom::{token}) {{\n'
 for n in ([4,8,16]if base==1 else [4,8,16,32]):
  x=chunks0[name,n,base];y=chunks0[name,n,base if base==1 else base+1]
  prefix+=f'    if (length == {n}) return weights + (vertical ? {x} : {y});\n'
 prefix+='  }\n'
prefix+='''  return nullptr;
}
} // namespace tq16
'''
(target/'TQ16RP.h').write_text(prefix)
