from core import *
src=stock/'source/Lib/CommonLib'
inl=(src/'E10Models.inl').read_text()
qpart=inl.split('unsigned State::additive(')[1]
defs={int(k):expr for k,expr in re.findall(r'const uint16_t q(\d+)=(.+?);',qpart)}
locals0='  [[maybe_unused]] const auto &p = memory;\n'+qpart[qpart.index('  [[maybe_unused]]'):qpart.index('  switch (g)')]
def fields():
 allowed={x['field']:codes.index(x['source']) for x in rows(meta/'allowed.csv')}
 ls=inl.splitlines()
 alltests=[{}for i in range(20)]
 caps=[[0,0]for i in range(20)]
 for row in rows(meta/'table_bits.csv'):
  mod=int(row['group']);g=int(row['family'])
  if mod==2:continue
  l=int(row['source_lines']); line=ls[l-1]
  if mod==3:caps[g][1]+=1
  ma=re.search(r'\+=\s*(?:(weights|fullScore)\[(\d+)\]\[(.+)\]|(weight)<(\d+)>\((\d+),\s*(.+)\));',line)
  assert ma,(l,line)
  conds=(ma[3] or ma[7]).split(' | ');assert len(conds)==6
  for j,cond in enumerate(conds):
   tag,sect=row[f'b{j}'].split('@')
   if sect=='B':idx=0
   elif tag=='ratio':idx=10;assert f'ratio_L{l}_b{j}'in allowed
   elif tag not in allowed:continue
   else:idx=allowed[tag]
   if tag=='ratio':
    cond=cond.split('<<')[0].strip()
    while cond.count('(')>cond.count(')'):cond=cond[1:]
   else:
    value=int(re.search(r'<=\s*(\d+)',cond)[1])
    var={'ctx':'c','q0':'c','q1':'raw'}.get(tag,tag)
    if var.startswith('t'):var='texture9['+var[1:]+']'
    cond=f'({var}<={value})'
   assert cond.count('(')==cond.count(')'),cond
   if cond in alltests[g]:assert idx==alltests[g][cond]
   alltests[g][cond]=idx
 for g,b in re.findall(r'case (\d+):(.+?)(?=case |default:)',qpart,re.S):
  g=int(g);pref=b.split('if (shortPath)')[0]
  caps[g][0]=len(re.findall(r'\+=\s*(?:fullScore|weight<)',pref))
 slots=[[-1,-1]for _ in range(20)]
 for j,t in enumerate(['limited','request']):
  part=inl.split('unsigned State::'+t+'(')[1].split('unsigned State::')[0].split('#elif')[0]
  for g,b in re.findall(r'case (\d+):(.+?)(?=case |default:)',part,re.S):
   x=re.search(r'return project<(-?\d+)>',b)
   if x:slots[int(g)][j]=int(x[1])
 assert sum(b for a,b in caps)==354 and sum(1 for a,b in slots if b>=0)==6
 fs=[list(t.items())for t in alltests]
 return fs,caps,slots
def equations(exprs):
 q=set()
 def rec(e):
  for x in re.findall(r'\bq(\d+)\b',e):
   i=int(x)
   if i not in q:
    q.add(i);rec(defs[i])
 for x in exprs:rec(x)
 return ''.join('    const uint16_t q%d=%s;\n'%(i,defs[i])for i in sorted(q))
# The same gates are used by the collector and by the deployable, isolated profiles.
eligible=['true','memory.tick!=0','(a.lw0||a.aw0)','(a.lw0||a.aw0)','(a.inter && texture9[12])','(a.inter && texture9[88])','(a.inter && texture9[12] && a.channel==0)','(a.inter && texture9[143])','(a.phase!=0)','true','(g==10||g==11||g==13||g==16)','(a.inter && texture9[12])']
def prepare():
 fs,caps,slots=fields()
 print('tests',list(map(len,fs)),caps,slots)
 put(meta/'definitions.json',dict(fs=fs,caps=caps,slots=slots,defs=defs))
 # Precompute the mask of applicable sources; the model can still choose to return zero.
 code='#include "trace.h"\nnamespace e10 {\nunsigned State::additive(unsigned g, unsigned c, unsigned raw,const BinProbModel_Std &m) const {\n'+locals0
 code+='  unsigned mask=(a.qp != 0 && a.qp <= 94) ? 1u : 0u;\n'
 for ix in range(1,12):code+=f'  if({eligible[ix]})mask|=(1u<<{ix});\n'
 code+='  sttrace::header(g,raw,mask);\n  auto *dst=sttrace::buf+5;\n  switch(g){\n'
 hdr='#pragma once\nnamespace st1 {\n'
 hdr+='constexpr unsigned sizes[]={'+','.join(str(len(t))for t in fs)+'};\n'
 hdr+='constexpr int slots[20][2]={'+','.join('{%d,%d}'%tuple(v)for v in slots)+'};\n'
 hdr+='constexpr int caps[20][2]={'+','.join('{%d,%d}'%tuple(v)for v in caps)+'};\n'
 hdr+='constexpr int maxtest='+str(max(map(len,fs)))+';\n'
 hdr+='constexpr int tag[20][maxtest]={\n'
 for g,t in enumerate(fs):
  exprs=[x[0]for x in t]
  code+='  case %d:{\n'%g+equations(exprs)
  for ix in range(0,len(t),8):
   code+=f'    dst[{ix//8}]=uint8_t('+' | '.join(f'(unsigned({s})<<{j})'for j,s in enumerate(exprs[ix:ix+8]))+');\n'
  code+='    break; }\n'
  hdr+='{'+','.join(str(x[1])for x in t)+'},\n'
 code+='  } return raw;\n}\n}\n'
 hdr+='};\n}\n'
 put(lab/'extract.inl',code);put(lab/'schema.h',hdr)
 put(lab/'odds.h','#pragma once\nnamespace st1 {\n'+inl[inl.index('struct Ratio'):inl.index('\n}\n} // namespace e10')]+ '\n}\n')
 h=(src/'Contexts.h').read_text()
 put(lab/'cal.h','#pragma once\nnamespace st1 {\n'+h[h.index('inline int floor2'):h.index('namespace e10 {\nstruct Point')].replace('}\nnamespace e10 {\nstruct Moment','struct Moment'))
if __name__=='__main__':prepare()
