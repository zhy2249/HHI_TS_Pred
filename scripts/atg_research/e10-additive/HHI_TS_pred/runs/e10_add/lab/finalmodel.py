from pathlib import Path as P
import re,json,sys,shutil
base=P('prev/source/Lib'); dst=P('proj/source/Lib')
def save(name,text):
 p=dst/name
 if not p.exists() or p.read_text()!=text:p.write_text(text)
def get(name):return (base/name).read_text()
cdir=P(sys.argv[1]);variant=sys.argv[2];compact='packed' in sys.argv; pulses='pulses' in sys.argv
ident=int(dict(l.split()for l in (cdir/'order.txt').read_text().splitlines())[variant])
ra_id=ident+32
assert ident not in (0xa201,0xa211,0x6d01,0xa213,0x5d01)
def fieldmap():
 h=P('lab/E10/Evidence.h').read_text()
 z={int(k):v for k,v in re.findall(r'z\[(\d+)\]=([^;]+);',h)if not v.startswith('=')}
 for j in range(4):
    t=16+4*j
    z[t]=f'uint16_t(p.history>>{16*j})'
    z[t+1]=f'z[{t}]>>1'
    z[t+2]=f'z[{t}]?1+families[z[{t+1}]-1]:0'
    z[t+3]=f'z[{t}]?1+2*(z[{t+1}]==a.c+1)+(z[{t}]&1):0'
 z[33]='8*(z[16]&1)+4*(z[20]&1)+2*(z[24]&1)+(z[28]&1)'
 for i in range(12):z[40+i]=f'n.size[{i+2}]'
 for i in range(14):z[54+i]=f'n.geo[{i+2}]'
 for i in range(16):z[80+i]=f'n.spectrum[{i}]'
 for j,path in enumerate(['p.global','p.local[g]','p.pole[g]']):
    for i,exp in enumerate(['f','m/8','s/64']):
        z[112+3*j+i]='clip(8192+'+('((r>=256)?1:-1)*'if j==2 else '')+path+'.'+exp+')'
 for i in range(144):z[176+i]=f'n.t[{i}]'
 assert len(z)==320
 obs=P('lab/E10/Observation.h').read_text()
 for k,arr in [('shape','size'),('geo','geo'),('fs','spectrum')]:
    names=re.search('const uint16_t '+k+r'\[\d+\]=\{([^\n]+)\}',obs)[1].split(',')
    for idx,v in enumerate(names):
       z={q:x.replace(f'n.{arr}[{idx}]',v.replace('a.','this->a.').replace('e.','evidence.')) for q,x in z.items()}
 return z
z=fieldmap()
def expression(i):
 s=z[i].replace('n.t[','texture9[')
 # Cross multiply rather than divide for the five exact ratio tests below.
 return re.sub(r'z\[(\d+)\]',r'q\1',s)
def load(prefix,g):
 s=(prefix/f'{g}.add').read_text().splitlines();n,w=map(int,s[0].split());assert w==6
 blocks=[]
 for j in range(n):
    addr=list(map(int,s[2*j+1].split()));vals=list(map(int,s[2*j+2].split()))
    assert len(addr)==12 and len(vals)==64 and max(map(abs,vals))<=127
    blocks.append((list(zip(addr[::2],addr[1::2])),vals))
 return blocks
def test(f,t):
 # Only replace a quotient by its exact integer threshold condition.
 if f==159: return f'64*s<{t+1}u*unsigned(N+1)'
 if f==166: return f'64*occ<{t+1}u*unsigned(mass+1)'
 if f==172: return f'64*(x*x+y*y)<int64_t({t+1})*(int64_t(u)*u+int64_t(v)*v+1)'
 return f'q{f}<={t}'
def project(g,blocks,rows,tag):
 use=set();acc=[];bias=0;partial=0
 shortfile=cdir/variant/'short'
 qp,cap=(int(shortfile.read_text().split()[0]),int(shortfile.read_text().split()[1+g])) if shortfile.exists() else (0,len(blocks))
 initial=len(rows)
 prefix=[]
 for cuts,vals in blocks:
    order=len(rows); terms=[]
    for b,(f,t)in enumerate(cuts):
      if f not in [159,166,172]:use.add(f)
      terms.append('(%s)'%test(f,t) if not b else ('((%s)<<%d)'%(test(f,t),b)))
    if len(rows)-initial<cap:prefix.extend(f for f,t in cuts if f not in (159,166,172))
    addr=' | '.join(terms)
    if tag=='packed':
      levels=sorted(set(vals));sc=next(x for x in (1,2,4,8,16) if all((w-levels[0])%x==0 and (w-levels[0])//x<16 for w in vals))
      if len(rows)-initial<cap:partial+=levels[0]
      bias+=levels[0];q=[(v-levels[0])//sc for v in vals]
      rows.append([q[k]+16*q[k+32]for k in range(32)])
      acc.append('    d%d += weight<%d>(%d, %s);'%(order%4,sc,order,addr))
    else:
      rows.append(vals)
      acc.append('    d%d += fullScore[%d][%s];'%(order%4,order,addr))
 while True:
    n=len(use)
    for i in list(use):use.update(map(int,re.findall(r'z\[(\d+)\]',z[i])))
    if n==len(use):break
 assert pulses or not any(112<=i<=127 for i in use)
 begin=set(prefix)
 while True:
    n=len(begin)
    for i in list(begin):begin.update(map(int,re.findall(r'z\[(\d+)\]',z[i])))
    if n==len(begin):break
 def emit(ids):return ['    const uint16_t q%d=uint16_t(%s);'%(i,expression(i))for i in sorted(ids)]
 src=emit(begin)+['    int d0 = %d, d1 = 0, d2 = 0, d3 = 0;'%partial]+acc[:cap]
 if cap!=len(blocks):
    src+=['    if (shortPath) return finish(raw, (d0 + d1) + (d2 + d3));']
    if bias!=partial:src+=['    d0 += %d;'%(bias-partial)]
    src+=emit(use-begin)+acc[cap:]
 src+=['    return finish(raw, (d0 + d1) + (d2 + d3));']
 return '\n'.join(src)
def generate():
 rows=[];wide=[];cases=[];mask=[]
 profile=set(map(int,(cdir/variant/"direct").read_text().split()))
 for g in range(20):
    blocks=load(cdir/variant,g)
    if not blocks:
      mask.append(g);continue
    cases.append('  case %d:\n  {\n'%g+project(g,blocks,wide if g in profile else rows,'direct' if g in profile else 'packed')+'\n  }')
 typ='uint8_t' if compact else 'int8_t'
 body='''// Joint model. Each six-bit address uses only observations available on
// entry. No table response feeds another address or limits another score.
namespace e10 {
unsigned jointCode(bool reordered) { return reordered ? 0x%04Xu : 0x%04Xu; }
namespace {
alignas(64) constexpr %s joint[][%d] = {
'''%(ra_id,ident,typ,32 if compact else 64)
 body+='\n'.join('  {'+','.join(map(str,row))+'},'for row in rows)+'\n};\n'
 body+='// Dense syntax families read signed bytes directly.\nalignas(64) constexpr int8_t fullScore[][64] = {\n'+'\n'.join('  {'+','.join(map(str,row))+'},'for row in wide)+'\n};\n'
 print('byte tables',len(wide),'packed',len(rows))
 if compact:
    body+='''template<int step> inline int weight(unsigned table, unsigned addr)
{
  unsigned v = joint[table][addr & 31];
  return step * int((v >> ((addr >> 5) * 4)) & 15u);
}
'''
 body+='''// Quarter ticks of the frozen 97-state log-odds grid. Saturate once.
// All products and partial sums are within signed 32-bit range.
inline unsigned finish(unsigned raw, int delta)
{
  const unsigned h = unsigned(std::clamp(delta + 194, 0, 384)) >> 2;
  return oddsRow(raw, int(h));
}
}
unsigned State::additive(unsigned g, unsigned c, unsigned raw, const BinProbModel_Std &m) const
{
  const auto &p = memory;
  // G3_LIVE_FEATURES
  [[maybe_unused]] const int r=raw, w=this->a.lw,h=this->a.lh,lw=this->a.lw0,lh=this->a.lh0,aw=this->a.aw0,ah=this->a.ah0;
  [[maybe_unused]] const int x=a.x, y=a.y, u=a.xEnd, v=a.yEnd, s=a.position, N=a.span, k=a.kind;
  [[maybe_unused]] const int mass=a.mass, occ=a.occupied;
  switch (g)
  {
'''+ '\n'.join(cases)+'''
  default: return raw;
  }
}
} // namespace e10
#endif
'''
 rawobs=P("lab/E10/Observation.h").read_text()
 rmap=dict(re.findall(r'z\.(\w+)=([^;]+);',rawobs))
 rmap.update(c='c',r='raw',fast='m.getStateUsed().first',slow='m.getStateUsed().second',first='m.getState().first',second='m.getState().second')
 def rx(m):
    t=rmap[m.group(1)]
    return '('+t.replace('p.spectra','spectra').replace('e.','evidence.')+')'
 body=re.sub(r'(?<!->)\ba\.(\w+)',rx,body)
 short=(cdir/variant/'short')
 cond='  // Select the table budget from the slice QP tag before reading any scores.\n  const bool shortPath = (a.qp != 0 && a.qp <= '+short.read_text().split()[0]+');' if short.is_file() else ''
 body=body.replace('  // G3_LIVE_FEATURES',cond)
 print(variant,'tables',len(rows),'bytes',len(rows)*len(rows[0]),'skip',mask,'ids',hex(ident),hex(ra_id))
 return body,mask
body,mask=generate()
lib='CommonLib/'
cpp=get(lib+'Contexts.cpp')
cpp=cpp[:cpp.index('// Frozen U3p deep only.')]+body
save(lib+'Contexts.cpp',cpp)
h=get(lib+'Contexts.h')
begin=h.index('#else\nnamespace e10 {\nstruct Point{')
p=h[:begin];h=h[begin:]
h=h[:h.index('struct Region{')]+h[h.index('template<class State,class Prob> inline Point point'):]
h=h.replace('const Prob&m){','const Prob&m,unsigned raw){').replace('z.r=m.state_est()','z.r=uint16_t(raw)')
h=h[:h.index('struct Point{')]+h[h.index('inline unsigned bits('):]
if not pulses:
 h=h[:h.index('struct Pulse{')]+'''struct Memory
{
  uint64_t history=0;
  uint16_t last=0;
  uint32_t tick=0;
  void observe(unsigned c, unsigned r, unsigned y)
  {
    last=uint16_t(r);
    history=(history<<16)|(2+2*c+y);
    ++tick;
  }
};
''' + h[h.index('inline uint16_t clip'):]
h=h.replace('  Region region{};\n  unsigned prev=~0u;\n','')
h=h[:h.index('  unsigned predict(const Point&);')]+'''  unsigned additive(unsigned g, unsigned c, unsigned raw, const BinProbModel_Std &m) const;
  unsigned run(unsigned c, unsigned raw, const BinProbModel_Std &m) const
  {
    const unsigned g = families[c];
'''+('    if ('+' || '.join('g == '+str(v)for v in mask)+') return raw;\n' if mask else '')+'''    return additive(g, c, raw, m);
  }
''' + h[h.index('  void advance(unsigned c, unsigned r, unsigned, unsigned y)'):]
h=h.replace('uint16_t node=0,tu=0;', 'bool seenNode = false;').replace('a.clearCoeff(); a.tu=++tu;','a.clearCoeff();').replace('site,node,tu,phase','site,phase')
save(lib+'Contexts.h',p+h)
n=lib+'ContextModelling.cpp'
st=get(n)
assert st.count('a.node = ++p.node;')==1
st=st.replace('a.node = ++p.node;', 'p.seenNode = true;')
save(n,st)
for n in ['EncoderLib/CABACWriter.cpp','DecoderLib/CABACReader.cpp']:
 s=get(n)
 a='#else\n    a.qp = cs.slice->m_iSliceQp + 64;'
 assert s.count(a)==1
 s=s.replace(a,a+'''\n    // A pre-CTU bin may already have published the empty node (QP tag 0).
    // Keep that tag until the first real node in this arithmetic substream.
    if (!p.seenNode && p.memory.tick) a.qp = 0;
    // No stale node evidence at a new CTU, including syntax before its first node.
    std::fill_n(p.texture9, 144, uint16_t(0));''')
 save(n,s)
s=get(lib+'CommonDef.h')
s=s[:s.index('constexpr const char *revision =')]+'''constexpr const char *revision = profile == 1 ? "VRM-L" : profile == 2 ? "W1" : "J3-Add";
#if JVET_BJUT_ATG_E10 == 3
unsigned jointCode(bool reordered);
#endif
inline unsigned code(unsigned m, bool reordered)
{
  if (m != profile) return 0;
#if JVET_BJUT_ATG_E10 == 3
  return jointCode(reordered);
#else
  if (profile == 1) return reordered ? 0xA211u : 0xA201u;
  return 0x5D01u;
#endif
}
inline unsigned fromCode(unsigned id, bool reordered)
{
  return id == code(profile, reordered) ? profile : 0;
}
'''+s[s.index('constexpr int encoderMode()'):]
save(lib+'CommonDef.h',s)
s=get(lib+'TypeDef.h').replace('E10 Light.','E10 Light / J3-Add.').replace('U3p deep (joint, default)','J3-Add (pure additive joint, default)').replace('3 6D01/A213.','3 B401/B421.')
save(lib+'TypeDef.h',s)
