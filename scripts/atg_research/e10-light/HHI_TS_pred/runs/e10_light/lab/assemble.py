from compact import *
import shutil
u3=P(sys.argv[1])/'source/Lib/CommonLib/E10'
w1=P(sys.argv[2])/'source/Lib/CommonLib/E102'
dst=P('proj/source')
if not dst.exists():shutil.copytree('prev/source',dst)
def read(n):return (P('prev/source/Lib')/n).read_text()
def put(n,s):
 dstpath=(dst/'Lib'/n)
 if dstpath.read_text()!=s:dstpath.write_text(s)
def patch(n,fn):put(n,fn(read(n)))
def sub(s,a,b,new):
 i=s.index(a);return s[:i]+new+s[s.index(b,i+len(a)):]
def strip(path):
 return re.sub(r'^#(?:pragma once|include [^\n]+)\n','',path.read_text(),flags=re.M).replace('e102','e10')
def replace(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
mode='JVET_BJUT_ATG_E10'
cc='CommonLib/'
put(cc+'TypeDef.h',sub(read(cc+'TypeDef.h'),'// E10 A0 / RA1','#define JVET_BJUT_ATG_E10 3','''// E10 Light. The only selection control. Rebuild encoder and decoder together.
// 0 retrained Current, 1 VRM-L (temporal only), 2 W1 (no temporal input),
// 3 U3p deep (joint, default). Reordered streams use RA sampling for 1 and 3.
// SPS identities (LB / RA): 1 A201/A211, 2 5D01/5D01, 3 6D01/A213.
'''))
common=read(cc+'CommonDef.h')
common=sub(common,'constexpr unsigned limit = 17;', 'enum Inputs', '''constexpr unsigned profile = JVET_BJUT_ATG_E10;
constexpr unsigned limit = 3;
constexpr const char *revision = profile == 1 ? "VRM-L" : profile == 2 ? "W1" : "U3p-deep";
// The old W1 and low-delay U3p deep syntax are bit-exact. No A0 stream
// may be interpreted using these predictors.
constexpr unsigned code(unsigned m, bool reordered)
{
  if (m != profile) return 0;
  if (profile == 1) return reordered ? 0xA211u : 0xA201u;
  if (profile == 2) return 0x5D01u;
  return reordered ? 0xA213u : 0x6D01u;
}
constexpr unsigned fromCode(unsigned id, bool reordered)
{
  return id == code(profile, reordered) ? profile : 0;
}
constexpr int encoderMode() { return int(profile); }
''')
put(cc+'CommonDef.h',common)
patch('../App/EncoderApp/encmain.cpp',lambda s:replace(s,'E10 A0 experiment=%d profile=%u\\n", JVET_BJUT_ATG_E10, e10::profile','E10 Light group=%u model=%s\\n", e10::profile, e10::revision'))
patch(cc+'SequenceParameterSet.h', lambda s:s.replace('retain RA1 even if','retain reordered sampling even if'))
patch('DecoderLib/VLCReader.cpp',lambda s:s.replace('check A0/RA1 revision and TypeDef.h group','use matching E10 Light group and revision').replace('E10 decoder revision=%s profile=%u identity=0x%04X\\n", ra ? "RA1" : "A0",','E10 Light model=%s sampling=%s group=%u identity=0x%04X\\n", e10::revision,\n        e10::profile == 2 ? "none" : ra ? "RA" : "LB",'))
for file in ['Picture.h','Picture.cpp']:
 text=read(cc+file).replace('#if JVET_BJUT_ATG_E10\n#if JVET_BJUT_ATG_E10\n','#if JVET_BJUT_ATG_E10\n').replace('} // namespace e10\n#endif\n\n#endif','} // namespace e10\n#endif')
 text=text.replace('#if JVET_BJUT_ATG_E10\n','#if JVET_BJUT_ATG_E10 == 1 || JVET_BJUT_ATG_E10 == 3\n')
 put(cc+file,text)
for file in ['DecoderLib/BinDecoder.cpp','EncoderLib/BinEncoder.cpp']:
 text=read(file)
 text=replace(text,'  const unsigned row=path.mode ? path.request(ctxId,probModel) : raw;', '''  const unsigned row = path.mode ? path.run(ctxId, raw, probModel) : raw;''')
 text=replace(text,'#if JVET_BJUT_ATG_E10\n  if(path.mode)path.advance(ctxId,raw,bin);','#if JVET_BJUT_ATG_E10 >= 2\n  if (path.mode) path.advance(ctxId, raw, row, bin);')
 put(file,text)
for file in ['DecoderLib/CABACReader.cpp','EncoderLib/CABACWriter.cpp']:
 text=read(file)
 def edit(m):
  block=m[1]
  cond='#if JVET_BJUT_ATG_E10'
  if 'a.qp = cs.slice' in block:
   flag='m_path' if 'Writer' in file else 'm_binDecoder.path.mode'
   p='m_path->' if 'Writer' in file else 'm_binDecoder.path.'
   block=block.replace('    a.qp = cs.slice->m_iSliceQp + 64;', '''#if JVET_BJUT_ATG_E10 == 2
    if (!p.memory.tick) p.qpReady = true;
    a.qp = p.qpReady ? cs.slice->m_iSliceQp + 64 : 0;
#else
    a.qp = cs.slice->m_iSliceQp + 64;
#endif''')
   cond=f'#if JVET_BJUT_ATG_E10 == 1\n  if ({flag}) {p}beginCtu(!cs.slice->isIntra());\n#elif JVET_BJUT_ATG_E10 >= 2'
  elif '::capture(' in block:cond+=' == 1 || JVET_BJUT_ATG_E10 == 3'
  elif 'a.col =' in block:cond+=' == 3'
  elif '::enterNode(' not in block and 'setPathMode' not in block:cond+=' >= 2'
  return cond+'\n'+block+'#endif'
 text=re.sub('#if JVET_BJUT_ATG_E10\n(.*?)#endif',edit,text,flags=re.S)
 put(file,text)
ch=read(cc+'ContextModelling.h')
ch=ch.replace('#if JVET_BJUT_ATG_E10\n','#if JVET_BJUT_ATG_E10 >= 2\n')
ch=ch.replace('''#if JVET_BJUT_ATG_E10 >= 2
namespace e10 {
unsigned typeOf(const CodingUnit &cu);
void capture(const CodingUnit &cu);''','''#if JVET_BJUT_ATG_E10
namespace e10 {
#if JVET_BJUT_ATG_E10 >= 2
unsigned typeOf(const CodingUnit &cu);
#endif
#if JVET_BJUT_ATG_E10 != 2
void capture(const CodingUnit &cu);
#endif''')
put(cc+'ContextModelling.h',ch)
# All three models share the same context-to-family assignment.
assert strip(w1/'Family.h').strip()==strip(u3/'Family.h').strip()
vcode,skip=vrm('V1/bal')
s=read(cc+'Contexts.h')
family=strip(u3/'Family.h')
common=s[:s.index('#if JVET_BJUT_ATG_E10\n#include <cstdint>')]
pair=s[s.index('// Active slice references'):s.index('struct State\n{')]
vs='''namespace e10 {
inline unsigned bits(unsigned x) { return x ? unsigned(32 - __builtin_clz(x)) : 0u; }
'''+pair+'''// A temporal-only predictor has no bin history, spatial, path or probability
// adaptation state. The raw CABAC row and context number are already known.
struct State
{
  unsigned mode = 0;
  bool inter = false;
  TemporalPair refs{};
  uint16_t texture9[144]{};
  void start() { const unsigned id = mode; *this = State{}; mode = id; }
  void beginCtu(bool predictive)
  {
    inter = predictive;
    std::fill_n(texture9, 144, uint16_t(0));
  }
  unsigned temporal(unsigned group, unsigned ctx, unsigned raw) const;
  unsigned run(unsigned ctx, unsigned raw, const BinProbModel_Std &) const
  {
    if (!inter) return raw;
    const unsigned g = families[ctx];
    if ('''+skip+''') return raw;
    return temporal(g, ctx, raw);
  }
};
} // namespace e10
'''
# W1 requires only the integer link and the selected QP budget.
link=strip(w1/'link102.h')
link=link[:link.index('inline int weight')]+link[link.index('// Linear interpolation'):link.index('inline int prob(')]+'}\n'
moment=strip(w1/'moment.h').split('constexpr bool active(')[0]+'}\n'
ws=link+moment+strip(w1/'Observation.h')+strip(w1/'State.h')
# Remove the unused all-feature materialiser from U3p. Its specialised
# per-family dependency closures are already present in Interval.inc.
us=strip(u3/'Observation.h')
ev=strip(u3/'Evidence.h')
ev=ev[:ev.index('inline void materialise')].replace('constexpr unsigned Dim=320;\nusing Input=std::array<uint16_t,Dim>;\n','')+'}\n'
us+=ev+strip(u3/'State.h')
us=us.replace('struct State\n{',pair+'struct State\n{\n  TemporalPair refs{};')
us=us[:us.index('  template<class Prob> unsigned request')]+'''  unsigned run(unsigned c, unsigned, const BinProbModel_Std &m)
  {
    if (prev != a.node) { sample(region, *this); prev = a.node; }
    return predict(point(*this, c, m));
  }
  void advance(unsigned c, unsigned r, unsigned, unsigned y)
  {
    memory.observe(c, r, y);
  }
};
} // namespace e10
'''
put(cc+'Contexts.h',common+'''#if JVET_BJUT_ATG_E10
#include <array>
#include <cmath>
#include <cstdint>
'''+family+'''
#if JVET_BJUT_ATG_E10 == 1
'''+vs+'''#elif JVET_BJUT_ATG_E10 == 2
'''+ws+'''#else
'''+us+'''#endif
#endif
#endif
''')
wengine=(w1.parent/'E102Engine.cpp').read_text().split('#include "E102/State.h"\n')[1].rsplit('#endif',1)[0].replace('e102','e10')
s=read(cc+'Contexts.cpp')
put(cc+'Contexts.cpp',s[:s.index('#if JVET_BJUT_ATG_E10')]+'''#if JVET_BJUT_ATG_E10 == 1 || JVET_BJUT_ATG_E10 == 3
'''+odds()+'''#endif

#if JVET_BJUT_ATG_E10 == 1
'''+vcode+'''#elif JVET_BJUT_ATG_E10 == 2
// Frozen E10.2 W1 (Scale/slow), both QP prefixes.
'''+wengine+'''#elif JVET_BJUT_ATG_E10 == 3
// Frozen U3p deep only. The other three profiles are not embedded.
'''+deep(u3)+'''#endif
''')
s=read(cc+'ContextModelling.cpp')
h=s[:s.index('namespace e10 {')]
# Preserve the upstream causal node hooks. Temporal sampling is shared by
# VRM-L and deep only, including A0 low-delay behavior and the RA1 guards.
wn=strip(w1/'Node.h').replace('inline unsigned typeOf','unsigned typeOf').replace('inline void enterNode','void enterNode')
bt=s[s.index('inline void splitView'):s.index('inline unsigned residual')]
stat=s[s.index('inline unsigned residual'):s.index('inline void contact')]
aux=s[s.index('inline void contact'):s.index('// One byte per 4x4')]
temp=s[s.index('// One byte per 4x4'):s.index('// Finite support')]
scale=s[s.index('// Finite support'):s.index('void enterNode(State& s')]
deepentry=s[s.index('void enterNode(State& s'):s.index('} // namespace e10')].replace('#if JVET_BJUT_ATG_E10 != 2\n','').replace('#endif\n','')
put(cc+'ContextModelling.cpp',h+'''#if JVET_BJUT_ATG_E10 == 2
'''+wn+'''
#else
namespace e10 {
#if JVET_BJUT_ATG_E10 == 3
'''+bt+'''#endif
'''+stat+'''#if JVET_BJUT_ATG_E10 == 3
'''+aux+'''#endif
'''+temp+'''#if JVET_BJUT_ATG_E10 == 1
void enterNode(State &s, const CodingStructure &cs, Partitioner &part, const bool (&)[6],
               const CodingUnit *, const CodingUnit *)
{
  if (!s.inter) return;
  if (!s.refs.ready) s.refs = selectReferences(*cs.slice);
  // At each coding node a single observation serves every subsequent bin.
  auto *t = s.texture9;
  std::fill_n(t + 74, 70, uint16_t(0));
  sampleBase(cs, part, s.refs, t, true, true, true);
  query6(s.refs.primary, part, t);
}
#else
'''+scale+deepentry+'''#endif
} // namespace e10
#endif
#endif
''')
