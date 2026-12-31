from base import *
src=(meta/'E10Models.inl').read_text()
header=(meta/'CommonDef.h').read_text()
def blocks(mode):
 variants={508:(2,22),567:(16,35)}
 b0,b1=variants[mode]
 pops=[('njThirty',range(4)),('nj3',[20,21,22,23,200,201,202]),('qTwo',[*range(b0*4,b0*4+4),*range(b1*4,b1*4+4)]),('additive',[2,3,4,5,7,8,9,11,15,16,17,18,19])]
 spans=[]
 for fn,items in pops:
  piece=src.split('State::'+fn+'(',1)[1].split('default:',1)[0]
  xs=re.split(r'\n  case (\d+):',piece);parts={int(k):u for k,u in zip(xs[1::2],xs[2::2])}
  for k in items:
   famid=families[k]if fn=='additive'else 'N01'if fn=='njThirty'else ('N05'if k<200 else'N04')if fn=='nj3'else ('N07'if k//4==b0 else'N08')
   yield famid,fn,k,parts[k]
if __name__=='__main__':
 for mode in [508,567]:
  unique=set();refs=set();other=set()
  for famid,fn,k,u in blocks(mode):
   deps=set()
   for line in u.splitlines():
    line=line.strip()
    z=re.search(r'const uint16_t ([a-z]\d+)\s*=\s*(.*);',line)
    if 'history'in line or any(a in deps for a in re.findall(r'\b\w+\b',line)):
     if z:unique.add(z[0]);deps.add(z[1])
     elif '<='in line:refs.add(line)
     else:other.add(line)
  print(mode,len(unique),len(refs),len(other));print('\n'.join(sorted(unique)));print('\n'.join(sorted(other))[:610])
 write(work/'history.txt','\n'.join([*sorted(unique),*sorted(refs)]))

