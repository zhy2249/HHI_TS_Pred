from env5 import *
import math
def original():
 verifym1()
 a=(oldcm/'E10Models.inl').read_text()
 rows0=[list(map(int,x.split(',')))for x in re.findall(r'\{([^}]+)\}',a.split('constexpr uint8_t joint[][32] = {')[1].split('};')[0])[:56]]
 assert len(rows0)==56 and all(len(x)==32 for x in rows0)
 t=a.split('State::additive')[1].split('case 2:')[0]
 expr={};banks=[];where=cc.defaultdict(set)
 for g in range(2):
  s=t.split(f'case {g}:')[1].split('case ')[0]
  for k,v in re.findall(r'const uint16_t q(\d+)=uint16_t\((.*?)\);',s):
   v=v.replace('this->','');assert expr.setdefault(int(k),v)==v
  data=[]
  for ee,i,line in re.findall(r'weight<(\d+)>\((\d+), ([^\n]+)',s):
   tests=[]
   for tok,b in re.findall(r'(q\d+|texture9\[\d+\])\s*<=\s*(\d+)',line):
    j=int(tok[1:]) if tok[0]=='q'else 176+int(tok[9:-1])
    if tok[0]!='q':expr[j]=tok
    tests.append([j,int(b)]);where[j].add(g)
   assert len(tests)==6,(g,line)
   assert int(i)==sum(len(z['tables'])for z in banks)+len(data)
   val=rows0[int(i)];data.append(dict(tests=tests,unit=int(ee),weights=[w&15 for w in val]+[w>>4 for w in val]))
  off=int(re.search(r'int d0 = (-?\d+)',s)[1]);banks.append(dict(g=g,bias=off,tables=data))
 assert [len(z['tables']) for z in banks]==[30,26]
 return expr,banks,where
def family(j):
 if j<2:return 'B'
 if j<16:return "P"
 if j<40:return 'H'
 if j<48 or 68<=j<=71:return 'P'
 if j<86:return 'S'
 if j<96:return 'F'
 if j<176:return 'A'
 k=j-176
 return 'G'if k in (12,27,28,29,31)else 'V' if k<48 or 106<=k<122 else 'R'if 74<=k<106 else'M'if 52<=k<74 and k not in (59,60,61)else'X'
def fields():
 expr,banks,where=original()
 add={2:'a.inter',3:'a.channel',4:'a.qt',5:'a.qp',6:'a.split',7:'a.part',8:'__builtin_popcount(a.legal)',9:'a.left',10:'a.above',11:'a.lw0',12:'a.lh0',13:'a.phase',14:'a.left+16*a.above',15:'a.split*4+a.part',25:'q24>>1',26:'uint16_t(p.history>>48)',27:'q26>>1',28:'p.last',29:'bits(p.tick)',30:'(q16&1)+2*(q20&1)+4*(q24&1)+8*(q26&1)',31:'(q16?1+2*(q17==c+1)+(q16&1):0)',32:'(q20?1+families[q21-1]:0)',33:'(q16?1+families[q17-1]:0)',36:'q16?1+(q16&1):0',37:'q20?1+(q20&1):0',38:'int(q17==q21)',39:'clip(2048+int(q21)-1-int(c))',43:'a.qt',45:'a.split',46:'a.part',48:'a.lw0',49:'a.lh0',70:'clip(32+w+h-2*a.depth)',71:'clip(16+lw-lh)',80:'a.lw0+a.lh0+a.aw0+a.ah0',81:'q62+q63',82:'q66+q67',83:'q60+q61',84:'evidence.support[0]+evidence.support[1]',85:'clip(16+aw-ah)',92:'q86+q87',93:'std::max(q90,q91)',94:'q88+q89',95:'q90+q91',104:'clip(2048+(int(m.getStateUsed().first)-m.getStateUsed().second)/16)',106:'clip(512+q100-q101)',107:'clip(512+q102-q103)',108:'clip(512+q100-r)',109:'clip(512+q101-r)',110:'std::abs(int(q100)-q101)',111:'std::abs(int(q102)-q103)',112:'std::min(r,511-r)',113:'(q100>>4)*32+(q101>>4)',114:'clip(512+q102-r)',115:'clip(512+q103-r)'}
 for j,k in enumerate(['offset','cover','thin','flags','narrow'],58):
  for v in range(2):add[58+2*(j-58)+v]=f'evidence.{k}[{v}]'
 for v in range(2):
  for j,name0 in [(52,'support'),(56,'half'),(86,'mean'),(88,'strong'),(90,'highest'),(116,'peaks')]:add[j+v]=f'evidence.{name0}[{v}]'
 for i in range(144):add[176+i]=f'texture9[{i}]'
 for j,x in add.items():expr.setdefault(j,x)
 # Only one name for each newly introduced expression.
 data=[];seen=set(expr[j] for j in where)
 for j,x in sorted(expr.items()):
  if not where[j]and x in seen:continue
  seen.add(x)
  b=family(j)
  if j in (9,10,11,12,14,116,117):b='F'if j>=116 else'S'
  data.append(dict(col=len(data),field=j,group=b,SF=int(0 in where[j]),type=int(1 in where[j]),expression=x))
 assert not set(k for t in data for k in map(int,re.findall(r'\bq(\d+)',t['expression'])))-{v['field']for v in data}
 return data,banks
def body(data,keep=None):
 selected={int(q['field']) for q in data}if keep is None else set(keep)
 for r in reversed(data):
  if int(r['field']) in selected:selected.update(map(int,re.findall(r'\bq(\d+)',r['expression'])))
 return '''  [[maybe_unused]] const auto &p=memory;
  [[maybe_unused]] const int r=int(raw),w=a.lw,h=a.lh,lw=a.lw0,lh=a.lh0,aw=a.aw0,ah=a.ah0;
'''+''.join(f"  const uint16_t q{t['field']}=uint16_t({t['expression']});\n"for t in data if int(t['field'])in selected)
def collector():
 data,banks=fields()
 put(meta/'original.json',banks);write(tables/'fields.csv',data)
 inc='''#include <cstdio>
namespace e10{
static void v5Record(const State &s,unsigned c,unsigned raw,unsigned y,const BinProbModel_Std&m){
  if (c>=25) return;
  const auto &a=s.a;const auto &memory=s.memory;const auto &texture9=s.texture9;const auto &evidence=s.evidence;
'''+body(data)+'''  static FILE *out=fopen("n1v5.dat","wb");
  uint16_t row[]={uint16_t(y),'''+','.join('q'+str(z['field'])for z in data)+'''};
  if(!out||fwrite(row,1,sizeof row,out)!=sizeof row)std::abort();
}
}
'''
 put(lab/'capture.h',inc)
 ref=er/'G3';lib='DecoderLib';obj=[]
 for nm in ['BinDecoder','CABACReader']:
  orig=ref/'source/Lib'/lib/(nm+'.cpp')
  assert sha(orig)==sha(src/'Lib'/lib/orig.name)
  t=orig.read_text()
  if nm=='BinDecoder':
   pos=t.index('template<class BinProbModel> unsigned TBinDecoder<BinProbModel>::decodeBin(')
   t=t[:pos]+'#include "capture.h"\n'+t[pos:].replace('path.mode ? path.run(ctxId, raw, probModel) : raw','raw',1).replace('  probModel.update(bin);','  e10::v5Record(path,ctxId,raw,bin,probModel);\n  probModel.update(bin);',1)
  else:t=replace(t,'m_binDecoder.setPathMode(slice.m_sps->m_e10Mode);','m_binDecoder.setPathMode(3);')
  f=lab/(nm+'.cpp');put(f,t);o=bin0/(nm+'.o');obj.append(o)
  subprocess.run(['g++',*flags(lib,ref),'-I'+str(orig.parent),'-c',f,'-o',o],check=True)
 bind('DecoderApp',obj,bin0/'Observer',ref)
 log('Observer',sha(bin0/'Observer'),len(data))
if __name__=='__main__':collector()
