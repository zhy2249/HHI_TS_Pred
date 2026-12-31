from pathlib import Path as P
import hashlib, re,os
base=P(__file__).resolve().parent
H=base/'HHI'
M=H/'source/Lib/CommonLib'
O=base.parents[3]/'e10-mixed/HHI_TS_pred/runs/e10_mixed/prod3'
def read(p):return (O/p.relative_to(H)).read_text()
def save(p,s):
    if not p.exists() or p.read_text()!=s:
        with p.open('w')as f:f.write(s);f.flush();os.fsync(f.fileno())
def replace(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
cm=read(H/'CMakeLists.txt')
t='add_subdirectory( "source/App/CabacTraining" )'
save(H/'CMakeLists.txt',replace(cm,t,t+'\nadd_subdirectory( "source/App/CabacModelTraining" )'))
x=read(M/'E10Models.inl')
h=read(M/'Contexts.h')
i=x.index('#if JVET_BJUT_ATG_E10 == 1 ||');j=x.index('#if JVET_BJUT_ATG_E10 == 1\n')
b=x[i:j].replace('#if JVET_BJUT_ATG_E10 == 1 || JVET_BJUT_ATG_E10 == 3','#if defined(CM_TRAINER) || JVET_BJUT_ATG_E10 == 1 || JVET_BJUT_ATG_E10 == 3')
a=h.index('namespace e10 {\ninline int floor2');f=h.index('namespace e10 {\nstruct Point{',a)
save(M/'E10Probability.h','''#pragma once
// Shared by the deployed probability engine and the offline integer replay.
#include <algorithm>
#include <cstdint>

'''+b+'#if defined(CM_TRAINER) || JVET_BJUT_ATG_E10 == 2\n'+h[a:f]+'#endif\n')
save(M/'Contexts.h',h[:a]+'#include "E10Probability.h"\n'+h[f:])
x=x[:i]+'''#include "E10Probability.h"
#include "E10ModelFingerprint.h"
#include "E10ModelWeights.inl"

#if defined(CM_COLLECT)
#include "Capture.h"
#define CM_SCORE(value) cabacmodel::recordScore(value)
#else
#define CM_SCORE(value) (value)
#endif

'''+x[j:]
w='''// CabacModelTraining v1. Generated integer weights. Keep all three groups together.
#pragma once
#include <cstdint>
namespace e10weights {
'''
finger=[]
s0=0
for g,name,arr,ctype,d in [(1,'weights','vrm','int8_t',64),(2,'coeff','w1','uint8_t',32),(3,'joint','joint4','uint8_t',32),(3,'fullScore','joint8','int8_t',64)]:
 p=re.search(r'alignas\(64\) (?:static )?constexpr '+ctype+' '+name+r'\[\]\[\d+\]\s*=\s*\{\n(.*?)\n\};',x,re.S)
 assert p,name
 rows=[[int(a)for a in re.findall(r'-?\d+',ln)]for ln in p[1].splitlines()]
 assert len(rows)=={'vrm':151,'w1':286,'joint4':292,'joint8':62}[arr] and all(len(t)==d for t in rows)
 if g!=s0:
    if s0:w+='#endif\n'
    s0=g
    w+=f'#if defined(CM_TRAINER) || JVET_BJUT_ATG_E10 == {g}\n'
    finger.append(14695981039346656037 ^ g)
 w+=f'alignas(64) static constexpr {ctype} {arr}[{len(rows)}][{d}] = {{\n'
 for r in rows:
    w+='  {'+','.join(map(str,r))+'},\n'
    for t in r:finger[-1]=((finger[-1]^(t&255))*1099511628211)%(1<<64)
 w+='};\n'
 repl='constexpr auto &'+name+' = e10weights::'+arr+';'
 if d==64:repl='#if defined(CM_COLLECT)\nconstexpr cabacmodel::SignedTable '+name+'{e10weights::'+arr+', '+str(292 if g==3 else 0)+'};\n#else\n'+repl+'\n#endif'
 x=x[:p.start()]+repl+x[p.end():]
save(M/'E10ModelWeights.inl',w+'#endif\n} // namespace e10weights\n')
print([hex(k)for k in finger])
x=replace(x,'  unsigned v=coeff[i][x&31];','''#if defined(CM_COLLECT)
  cabacmodel::address(i, x, 1u << s);
#endif
  unsigned v=coeff[i][x&31];''')
x=replace(x,'  unsigned v = joint[table][addr & 31];','''#if defined(CM_COLLECT)
  cabacmodel::address(table, addr, step);
#endif
  unsigned v = joint[table][addr & 31];''')
x=x.replace('>(a.r,d);','>(a.r,CM_SCORE(d));')
x=replace(x,'std::clamp(48 + delta, 0, 96)','std::clamp(48 + CM_SCORE(delta), 0, 96)')
x=replace(x,'std::clamp(delta + 194, 0, 384)','std::clamp(CM_SCORE(delta) + 194, 0, 384)')
assert x.count('CM_SCORE(d)')==39,x.count('CM_SCORE(d)')
x+='''
#undef CM_SCORE

namespace e10 {
#if JVET_BJUT_ATG_E10 == 1
const uint64_t modelFingerprint = e10weights::hashRows(e10weights::seed(1), e10weights::vrm);
#elif JVET_BJUT_ATG_E10 == 2
const uint64_t modelFingerprint = e10weights::hashRows(e10weights::seed(2), e10weights::w1);
#else
const uint64_t modelFingerprint = e10weights::hashRows(
  e10weights::hashRows(e10weights::seed(3), e10weights::joint4), e10weights::joint8);
#endif
} // namespace e10
'''
save(M/'E10Models.inl',x)
save(M/'E10ModelFingerprint.h','''#pragma once
#include <cstdint>

// This is an experiment discriminator, not an authentication mechanism.
namespace e10weights {
constexpr uint64_t seed(unsigned group) { return 14695981039346656037ULL ^ group; }
constexpr uint64_t appendByte(uint64_t h, uint8_t v) { return (h ^ v) * 1099511628211ULL; }
template<class Table> constexpr uint64_t hashRows(uint64_t h, const Table &table)
{
  for (const auto &row : table)
    for (auto value : row)
      h = appendByte(h, uint8_t(value));
  return h;
}
constexpr uint64_t original(unsigned group)
{
  return group == 1 ? 0x%016xULL : group == 2 ? 0x%016xULL : 0x%016xULL;
}
constexpr unsigned headerId(unsigned group, uint64_t fingerprint)
{
  if (fingerprint != original(group)) return 0xC710u + group;
  return group == 1 ? 0xA301u : group == 2 ? 0x5D01u : 0xB501u;
}
} // namespace e10weights
'''%tuple(finger))
p=M/'CommonDef.h';s=read(p)
s=replace(s,'#if JVET_BJUT_ATG_E10\nnamespace e10 {','#if JVET_BJUT_ATG_E10\n#include "E10ModelFingerprint.h"\nnamespace e10 {')
i=s.index('constexpr unsigned identity = profile');j=s.index('constexpr int encoderMode()',i)
s=s[:i]+'''extern const uint64_t modelFingerprint;
inline bool tuned() { return modelFingerprint != e10weights::original(profile); }
inline unsigned code(unsigned m) { return m == profile ? e10weights::headerId(profile, modelFingerprint) : 0; }
inline unsigned fromCode(unsigned id) { return id == code(profile) ? profile : 0; }
'''+s[j:]
save(p,s)
p=M.parent/'EncoderLib/VLCWriter.cpp';s=read(p)
k='          xWriteCode(id, 16, "e10_identity");'
s=replace(s,k,k+'''
          if (e10::tuned())
          {
            xWriteCode(uint32_t(e10::modelFingerprint >> 32), 32, "e10_weights_hi");
            xWriteCode(uint32_t(e10::modelFingerprint), 32, "e10_weights_lo");
          }''')
save(p,s)
p=M.parent/'DecoderLib/VLCReader.cpp';s=read(p)
k='          CHECK(!pcSPS->m_e10Mode, "E10 model mismatch: use matching E10 Light group and revision");'
s=replace(s,k,k+'''
          if (e10::tuned())
          {
            uint32_t hi, lo;
            xReadCode(32, hi, "e10_weights_hi");
            xReadCode(32, lo, "e10_weights_lo");
            CHECK(((uint64_t(hi) << 32) | lo) != e10::modelFingerprint, "E10 weight fingerprint mismatch");
          }''')
k='        pcSPS->m_e10Mode, e10::code(pcSPS->m_e10Mode));'
s=replace(s,k,k+'''
    if (e10::tuned())
      msg(INFO, "E10 tuned weights=%08X%08X\\n", uint32_t(e10::modelFingerprint >> 32), uint32_t(e10::modelFingerprint));''')
save(p,s)
p=H/'source/App/EncoderApp/encmain.cpp';s=read(p)
k='  fprintf(stdout, "E10 Light group=%u model=%s\\n", e10::profile, e10::revision);'
save(p,replace(s,k,k+'''
  if (e10::tuned())
    fprintf(stdout, "E10 tuned identity=0x%04X weights=%08X%08X\\n", e10::code(e10::profile),
            uint32_t(e10::modelFingerprint >> 32), uint32_t(e10::modelFingerprint));'''))
