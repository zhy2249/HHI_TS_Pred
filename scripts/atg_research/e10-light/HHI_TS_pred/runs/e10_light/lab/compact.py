from pathlib import Path as P
import re,sys,math
from fractions import Fraction
def odds():
 q=[int(x) for x in re.findall(r'\d+',P('lab/E10/Rows.inc').read_text().split('= {')[1])]
 assert len(q)==97*512
 ratios=[]
 for k in range(97):
  lo,hi=Fraction(0),Fraction(100)
  for r,w in enumerate(q[512*k:512*k+512]):
   x=2*r+1;y=1024-x
   lo=max(lo,Fraction(w*y,(512-w)*x))
   if w<511:hi=min(hi,Fraction((w+1)*y,(511-w)*x))
  assert lo<hi
  for b in range(1,65536):
   a=-(-lo.numerator*b//lo.denominator)
   if hi.denominator*a<hi.numerator*b:break
  assert max(a,b)<=3525
  for r in range(512):
   t=a*(2*r+1);assert (512*t)//(t+(1023-2*r)*b)==q[512*k+r]
  ratios.append('{%d,%d}'%(a,b))
 print('exact probability rows',len(q),'bytes',4*len(ratios))
 return '''// An exact integer realization of the 97 x 512 frozen odds map.
// For x=2*r+1 and y=1024-x, each pair satisfies
//   q/(512-q) * y/x <= num/den < (q+1)/(511-q) * y/x
// simultaneously for all 512 target entries (upper endpoint infinite at 511).
// Largest numerator or denominator 3525. The shift fits in uint32_t.
namespace e10 {
namespace {
struct Ratio { uint16_t num, den; };
constexpr Ratio oddsRatio[97] = {
'''+''.join('  '+', '.join(ratios[j:j+8])+',\n' for j in range(0,97,8))+'''};
inline unsigned oddsRow(unsigned raw, int state)
{
  if (state == 48) return raw;
  const auto &p = oddsRatio[state];
  const uint32_t x = (2 * raw + 1) * p.num;
  const uint32_t y = (1023 - 2 * raw) * p.den;
  return (x << 9) / (x + y);
}
}
} // namespace e10
'''
def vrm(where):
 rows=[];func=[];used=set();skip=[]
 for g in range(20):
  path=P(where,f'{g}.bound')
  vals=iter(map(int,path.read_text().split()))
  n=next(vals);assert next(vals)==6
  if n==0:skip.append(g);continue
  func.append('  case %d:'%g)
  for i in range(n):
   expr=[]
   for j in range(6):
    idx=next(vals);cut=next(vals)
    used.add(idx)
    assert idx in (0,1) or 176<=idx<=200 or 208<=idx<=219 or 228<=idx<=232 or 238<=idx<=319
    name={0:'ctx',1:'raw'}.get(idx,'t[%d]'%(idx-176))
    expr.append('((%s <= %d) << %d)'%(name,cut,j))
   func.append('    delta += weights[%d][%s];'%(len(rows),' | '.join(expr)))
   a=[]
   for j in range(64):
    v=next(vals);assert -18<=v<=18 and (next(vals),next(vals))==(0,96)
    a.append(v)
   rows.append('  {'+','.join(map(str,a))+'},')
  assert next(vals,None) is None
  func.append('    break;')
 print('temporal model',where,len(rows),len(used),skip)
 return '''namespace e10 {
// Each group uses only the current context, its original row and temporal
// observations. All six predicates within an address can run in parallel.
// Signed corrections share a single terminal clamp and integer odds map.
namespace {
alignas(64) constexpr int8_t weights[][64] = {
'''+ '\n'.join(rows)+'''
};
}
unsigned State::temporal(unsigned group, unsigned ctx, unsigned raw) const
{
  const auto *t = texture9;
  int delta = 0;
  switch (group)
  {
'''+ '\n'.join(func)+'''
  default:
    return raw;
  }
  return oddsRow(raw, std::clamp(48 + delta, 0, 96));
}
} // namespace e10
''', ' || '.join('g == '+str(i) for i in skip)
def deep(u3):
 src=(u3/'Interval.inc').read_text()
 # Only the first profile, all 20 families. The other 3 profiles are excluded.
 first=src.index('\n',src.index('matrix[][64]='))+1
 entries=src[first:].splitlines()[:524]
 assert all(row.startswith('{{')and row.endswith(',')for row in entries)
 prefix=src[:first]+'\n'.join(entries)+'\n};\n'
 starts=re.search(r'starts\[\]\[20\]=\{\n(\{[^\n]+\})',src)[1]
 idx=list(map(int,re.findall('[0-9]+',starts)))+[len(entries)]
 body=src[src.index('inline int advance'):src.index('  case 20: {')]
 body=body.replace('requestRow(unsigned m,const','requestDeep(const').replace('starts[m-1][g]','starts[g]').replace('switch(policy[m-1][g])','switch(g)')
 assert 'm-1' not in body and 'switch(g)' in body
 for g,chunk in enumerate(re.split('  case [0-9]+: \\{',body)[1:]):
  assert re.findall(r'status=advance\(status,b\[(\d+)\]',chunk)==list(map(str,range(idx[g+1]-idx[g])))
 return 'namespace e10 {\nnamespace {\n'+prefix+'constexpr uint16_t starts[20] = '+starts+';\n'+body+'''  }
  return oddsRow(a.r, status);
}
}
unsigned State::predict(const Point &pt)
{
  return requestDeep(pt, region, memory);
}
} // namespace e10
'''
