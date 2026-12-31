from stats16 import *
import shlex
from port12 import sub
vers={'Sum384':('Z4',384,0xd670),'Sum512':('Z1',512,0xd690)}
hh=p/'e10-q2/HHI';cl=hh/'source/Lib/CommonLib';dl=hh/'source/Lib/DecoderLib';bd=hh/'build/vscode-r/source'
def getcases(name):
 if name=='additive':return {k:(k,0)for k in [2,3,4,5,7,8,9,11,15,16,17,18,19]}
 if name=='njThirty':return {0:(0,0),1:(1,0),2:(1,1),3:(1,2)}
 if name=='qTwo':return {**{64+k:(6,k)for k in range(4)},**{140+k:(14,k)for k in range(4)}}
 return {**{20+k:(13,k)for k in range(4)},**{200+k:(10,k)for k in range(3)}}
origin=[0,30,56,86,112,134,120,10,156,171,206,193,-1,16,210,229,58,244,259,274]
def address(expr,mask):
 cells=re.split(r'\s+\|\s+',expr.strip())
 assert len(cells)==6,expr
 code=[]
 for j,v in enumerate(cells):
  if re.search(r'<<\s*[0-5]\s*\)$',v):
   assert v.startswith('(')and int(re.search(r'<<\s*([0-5])\s*\)$',v)[1])==j,v
   v=v[1:v.rfind('<<')].strip()
  else:assert j==0,(v,expr)
  if mask>>j&1:code.append('('+v+'<<'+str(len(code))+')')
 return '('+'|'.join(code)+')'
def lookup(table,addr,layout,coef,decl,w):
 a=layout[table];mask=int(a['mask']);B=int(a['bits']);scale=int(a['step']);zero=int(a['zero'])
 assert w.shape==(64,)
 if mask==0:assert np.all(w==w[0]);return str(int(w[0])*coef+int(D[table,2]))
 off=[i for i in range(64)if i&~mask==0];cells=w[off].astype('i')
 assert all(w[q]==w[q&mask]for q in range(64))
 on=address(addr,mask);vname='s16row'+str(table)
 if len(cells)==2:
  return '(%d+(%d)*%s)'%(int(cells[0])*coef+int(D[table,2]),int(cells[1]-cells[0])*coef,on)
 if B==4:
  code=(cells-zero)//scale
  assert np.array_equal(cells,code*scale+zero)and code.min()>=0 and code.max()<=15
  vals=(code[::2]+16*code[1::2]).tolist()
  expr=f's16pick({vname},{on})';typ='uint8_t'
 else:vals=cells.tolist();expr=f'int({vname}[{on}])';typ='int8_t'
 s=f'static constexpr {typ} {vname}[]={{'+','.join(map(str,vals))+'};'
 if table in decl:assert decl[table]==s
 decl[table]=s
 return '(%d+(%d)*%s)'%(int(D[table,2])+coef*zero,coef*scale,expr)
def generate(key):
 layout=[x for x in tab16('mixed_layout')if x['key']==key]
 assert all(int(x['row'])==j for j,x in enumerate(layout))and len(layout)==354
 a=np.fromfile(sig(key),dtype='i1').reshape(354,64)
 z=(cl/'E10Models.inl').read_text()
 decl={};calls=[];text=[]
 for fname in ('additive','njThirty','nj3','qTwo'):
  active=getcases(fname)
  body='unsigned State::'+fname+'('+z.split('unsigned State::'+fname+'(',1)[1].split('default:',1)[0]
  head=body[:body.index('  case 0:' if fname in ('additive','njThirty')else'  case ')]
  txt=head
  for j,b in re.findall(r'  case (\d+):[^\n]*\n  \{\n(.*?)\n  \}',body,re.S):
   j=int(j)
   if j not in active:continue
   g,t=active[j]
   txt+='  case '+str(j)+': {\n'
   seen=set()
   for l in b.splitlines():
    if re.search(r'^\s*[ds]\d \+= -?\d+;',l):continue
    l=re.sub(r'int d0 = -?\d+, d1',r'int d0 = 0, d1',l)
    if re.search(r'\b[sd][0-3]\s*[-+]=',l):
     grab=re.search(r'(?:weight<\d+>|njCell<\d+>|qpNibble)\((\d+),\s*(.+)\);$',l)
     if not grab:grab=re.search(r'(?:fullScore|nj3Byte|qpOctet)\[(\d+)\]\[(.+)\];$',l)
     assert grab,(fname,j,l)
     h=int(grab[1])-origin[g]
     assert 0<=h<width[g]and h not in seen,(fname,j,h,l)
     seen.add(h);table=index[g]+h
     a0=re.match(r'(.*?\b[sd][0-3])\s*[-+]=',l)
     coef=int(D[table,3+t]);assert coef!=0
     l=a0[1]+' += '+lookup(table,grab[2],layout,coef,decl,a[table])+';'
     calls.append(table)
    txt+=l+'\n'
   txt+='  }\n'
  txt+='  default: std::abort();\n  }\n}\n'
  text.append(txt)
 assert set(calls)==set(range(354))
 source='''#pragma once
namespace e10 {
namespace {
inline int s16pick(const uint8_t* q,unsigned id){return int((q[id>>1]>>((id&1)*4))&15);}
inline unsigned finish(unsigned, int s){return unsigned(32768+std::clamp(s,-192,192));}
'''+ '\n'.join(decl[j]for j in sorted(decl))+'\n}\n'+'\n'.join(text)+'\n}\n'
 source=re.sub(r'(?m)^(\s*)const (?!auto& .*?=)',r'\1[[maybe_unused]] const ',source)
 # A comparison may be eliminated for all its consumers.
 return source
def create():
 for tag,k in vers.items():
  a=generate(k[0]);put(lab16/(tag+'.inl'),a)
  print(tag,len(a))
if __name__=='__main__':create()
