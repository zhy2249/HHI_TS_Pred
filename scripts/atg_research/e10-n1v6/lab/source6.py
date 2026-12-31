from layout6 import *
def body(data,keep=None):
 selected={int(q['field']) for q in data}if keep is None else set(keep)
 for r in reversed(data):
  if int(r['field']) in selected:selected.update(map(int,re.findall(r'\bq(\d+)',r['expression'])))
 return '''  [[maybe_unused]] const auto &p=memory;
  [[maybe_unused]] const int r=int(raw),w=a.lw,h=a.lh,lw=a.lw0,lh=a.lh0,aw=a.aw0,ah=a.ah0;
'''+''.join(f"  const uint16_t q{t['field']}=uint16_t({t['expression']});\n"for t in data if int(t['field'])in selected)
def compile_source(i,banks):
 prec=4
 lines=[];blocks=[];defs=[];address=[];data=read('fields')
 for h,q in enumerate(banks):
  use={x[0]for t in q['tables']for x in t['tests']}
  b=body(data,use)
  b+=f"  int d0 = {q['bias']}, d1 = 0, d2 = 0, d3 = 0;\n"
  for j,t in enumerate(q['tables']):
   w=t['weights'];assert min(w)>=0 and max(w)<1<<prec
   addr=' | '.join(f'(unsigned(q{v}<={u})<<{bit})'for bit,(v,u)in enumerate(t['tests']))
   if prec==4:
    w=[lo+16*hi for lo,hi in zip(w[:32],w[32:])]
   idx=len(lines)
   lines.append('  {'+','.join(map(str,w))+'},')
   exp=f"v5score<{t['unit']}>({idx}, {addr})" if prec==4 else f'v5table[{idx}][{addr}]'
   b+=f"  d{j%4} += {exp};\n"
  b+='  const int sum = (d0+d1)+(d2+d3);\n  return oddsRow(raw, std::clamp(sum + 194, 0, 384) >> 2);\n'
  header=('if (g == 0)'if h==0 else 'if (c < 16)' if len(banks)>2 and h==1 else 'if (c < 21)' if len(banks)>2 and h==2 else '')
  blocks.append(' '+header+' {\n'+b+' }\n')
 inc=(lab/'prefix.inc').read_text()
 inc+='''// N1-V6. Tables are constant. Comparisons are independent of score order.
namespace e10 {
'''+f'const unsigned n1Identity={hex(version(i))}u;\nconst char *const revision="V6-{i:02}-{name(i)}";\n'
 inc+='namespace {\nalignas(64) constexpr uint8_t v5table[]['+str(32 if prec==4 else 64)+'] = {\n'+'\n'.join(lines)+'\n};\n'
 if prec==4:inc+='''template<int step> inline int v5score(unsigned t, unsigned a){
  return step * int((v5table[t][a&31]>>((a>>5)*4))&15u);
}
'''
 inc+='''}
unsigned State::additive(unsigned g,unsigned c,unsigned raw,const BinProbModel_Std&m) const
{
'''+''.join(blocks)+'}\n} // namespace e10\n'
 return inc
