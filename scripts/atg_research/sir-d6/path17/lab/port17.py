from seventeen import *
from port12 import sub
def src(k):return (lab16/k).read_text()
def codes(s):
 for a,b in [('690','691'),('670','692'),('68f','670')]:
  s=s.replace('0xd'+a,'0xd'+b).replace('0xD'+a.upper(),'0xD'+b.upper())
 return s
def shift(s):
 return s.replace('from sixteen import *','from seventeen import *').replace('wk=work16;dist=pub16;srcdir=lab16;take=tab16;export=save16;tb=tb16','wk=work17;dist=pub17;srcdir=lab17;take=tab17;export=save17;tb=tb17').replace('replay16','replay17').replace('Read16','Read17').replace('D6-16','D6-17')
def names(s):
 return s.replace('Sum512','Pair17').replace('Sum384','Lean17').replace('Arc512','Sum384').replace('Arc384','Sum512')
def base(s):
 return s.replace('path15/tables/','path16/tables/')
def generate():
 z=codes(shift(src('replay16.cpp')))
 z=sub(z,('#include "input16.hpp"\n#include "arc15.hpp"','#include "driver17.hpp"'),('edge7::Large15 anchor;','fold16::Small15 anchor;'),('run16::Tape tape','route17::Tape tape'),('fold16::Large15 wide;','pack17::Pair wide;\n pack17::One one;'),('fold16::Small15 light;','pack17::Lean light;'),('wide.prepare(path);','one.prepare(path);wide.prepare(path);'),('wide.reset();','one.reset();wide.reset();'),('   if(code==0xd691)wide.begin(pos[now]);','   if(code==0xd693)one.begin(pos[now]);\n   if(code==0xd691)wide.begin(pos[now]);'),('else r.feed(light);','else if(method==0xd693)r.feed(one);else r.feed(light);'),('  if(method==0xd670)return anchor.query(e,z);','  if(method==0xd670)return tape.predict(anchor,e,z,scan);\n  if(method==0xd693)return tape.predict(one,e,z,scan);'),('  else if(method==0xd692)light.commit(y);','  else if(method==0xd692)light.commit(y);\n  else if(method==0xd693)one.commit(y);'),('0xd670,0xd692,0xd691','0xd670,0xd692,0xd691,0xd693'),('if(id==0xd670||id==0xd691||id==0xd692)','if(id==0xd670||id==0xd691||id==0xd692||id==0xd693)'),('[5]','[6]'),('k<5','k<6'))
 z=z.replace('m.direct.load12(argv[6],','m.direct.load12(argv[5],')
 put(lab17/'replay17.cpp',z)
 t=(lab17/'deploy17.hpp').read_text().replace('engine17.hpp','small17.hpp').replace('live17','pack17').replace('transport17','route17').replace('struct Replay','struct Tape')
 put(lab17/'driver17.hpp',t)
 z=shift(names(codes(base(src('charge16.py')))))
 z=sub(z,("0xd691:'Pair17'","0xd691:'Pair17',0xd693:'One17'"),("wk/'keys'/","work16/'keys'/"),("assert len(out)==5","assert len(out)==6"),('len(arr)//5','len(arr)//6'))
 put(lab17/'charge17streams.py',z)
if __name__=='__main__':generate()
