from features import *
from reprice import identity,tag
def variants():
 v=[(h,-1)for h in range(1,13)]
 for vv in rd(meta/'selection.json')['chosen'].values():
  for h,g in vv:
   if (h,g)not in v:v.append((h,g))
 return v
def model(h):
 f=(root/'models'/f'{h}.txt').read_text().splitlines()
 i=0;out=[]
 for g in range(20):
  k,n=map(int,f[i].split());i+=1;assert g==k;bank=[]
  for j in range(n):
   l=list(map(int,f[i].split()));i+=1
   assert len(l)==1+l[0]+(1<<l[0]);bank.append((l[1:1+l[0]],l[1+l[0]:]))
  out.append(bank)
 assert i==len(f)
 return out
def scope_ok(f,g):
 return f==-1 or f==g or f==20 and g<=1
def scoring(h,f):
 fs,caps,slots=fields()
 label=identity(h,f)
 s=f'''namespace e10 {{
const unsigned profile={h};
const unsigned identity=0x{tag(h,f):04X}u;
const char revision[]="E10-M1-ST1 id={h:02} module={codes[h]} scope={f} run={label}";
}} // namespace e10
'''
 if h==12:
  s+='#include "ST1Calibration.h"\nnamespace e10 {\n'
  s+='static constexpr int8_t routes[20][2]={'+','.join('{%i,%i}'%tuple(x)for x in slots)+'};\n'
  s+='''unsigned State::run(unsigned c, unsigned raw, const BinProbModel_Std &)
{
  const int slot=routes[families[c]][!(a.qp!=0&&a.qp<=94)];
  calSlot=int8_t(slot);
  if (slot<0) return raw;
  const int correction=st1::floor2(32*int(bias[slot])+512,10);
  return st1::parallel(int(raw),correction);
}
} // namespace e10
'''
  return s
 bank=model(h)
 s+='#include "ST1Odds.h"\nnamespace e10 {\nnamespace {\n'
 for g,cells in enumerate(bank):
  if not scope_ok(f,g):continue
  for i,(cols,w)in enumerate(cells):s+=f'constexpr int8_t f{g}_{i}[]={{'+','.join(map(str,w))+'};\n'
 s+='''inline unsigned finish(unsigned raw,int d) { return st1::oddsRow(raw,std::clamp(d+194,0,384)>>2); }
}
unsigned State::run(unsigned c, unsigned raw, const BinProbModel_Std &m) {
  const unsigned g=families[c];
'''
 if f>=0:s+='  if ('+('g>1'if f==20 else 'g!='+str(f))+') return raw;\n'
 if eligible[h]!='true':s+='  if (!('+eligible[h]+')) return raw;\n'
 s+='  [[maybe_unused]] const bool shortPath=a.qp!=0 && a.qp<=94;\n'+locals0
 s+='  switch (g) {\n'
 for g,cells in enumerate(bank):
  if not cells or not scope_ok(f,g):continue
  s+=f'  case {g}: {{\n'+equations([fs[g][c][0]for cols,w in cells for c in cols])
  s+='    int d=0;\n'
  for i,(cols,w)in enumerate(cells):
   if i==caps[g][0]:s+='    if (shortPath) return finish(raw,d);\n'
   expr=' | '.join(f'(unsigned({fs[g][c][0]})<<{j})'for j,c in enumerate(cols))
   assert fs[g][cols[0]][1]==h and all(fs[g][c][1]in (h,0)for c in cols)
   s+=f'    d+=f{g}_{i}[{expr}];\n'
  s+='    return finish(raw,d);\n  }\n'
 s+='  default:return raw;\n  }\n}\n} // namespace e10\n'
 return s
def make():
 out=proj/'source/Lib/CommonLib'
 for n,label in [('odds.h','ST1Odds.h'),('cal.h','ST1Calibration.h')]:
  s=(lab/n).read_text()
  if n=='cal.h':s=s.split('struct Moment')[0]+'}\n'
  put(out/label,s)
 code='// ST1 per-build static tables. Only the requested profile is compiled.\n'
 for i,(h,f)in enumerate(variants()):
  code+=('#if 'if i==0 else '#elif ')+f'JVET_BJUT_ATG_E10_ST1 == {h} && JVET_BJUT_ATG_E10_ST1_SCOPE == {f}\n'
  code+=scoring(h,f)
 code+='#else\n#error "Unknown ST1 method/scope pair"\n#endif\n'
 put(out/'ST1Scoring.inl',code)
if __name__=='__main__':make()
