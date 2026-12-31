from sixteen import *
from port12 import sub
def src(k):return (lab15/k).read_text()
def shift(s):return s.replace('from fifteen import *','from sixteen import *').replace('wk=work15;dist=pub15;srcdir=lab15;take=tab15;export=save15;tb=tb15','wk=work16;dist=pub16;srcdir=lab16;take=tab16;export=save16;tb=tb16').replace('replay15','replay16').replace('Read15','Read16').replace('D6-15','D6-16')
def names(z):return z.replace('Arc512','Sum512').replace('Arc384','Sum384').replace('PrismS','Arc512').replace('PrismH','Arc384')
def codes(s):
 for a,b in [('68f','690'),('65f','670'),('65d','68f')]:
  s=s.replace('0xd'+a,'0xd'+b).replace('0xD'+a.upper(),'0xD'+b.upper())
 return s
def replay():
 z=codes(shift(src('replay15.cpp')))
 z=sub(z,('#include "prism13.hpp"','#include "input16.hpp"'),('prism13::Compact anchor;','edge7::Large15 anchor;\n run16::Tape tape;int scan=0;'),('edge7::Large15 wide;','fold16::Large15 wide;'),('edge7::Small15 light;','fold16::Small15 light;'),(' void enter(unsigned index,int code){',' void enter(unsigned index,int code){scan=int(index);'),('return wide.query(e,z);','return tape.predict(wide,e,z,scan);'),('return light.query(e,z);','return tape.predict(light,e,z,scan);'),('assert(argc==6)','assert(argc==7||argc==8)'),('ifstream in("work/check.txt")','ifstream in(argc==8?argv[7]:"work/check.txt")'),('string stem=argv[3];','m.tape.load(argv[2],item,f,argv[6]);string stem=argv[3];'))
 put(lab16/'replay16.cpp',z)
def charge():
 z=codes(names(shift(src('charge15.py')))).replace('path13/tables/bvi_bits','path15/tables/bvi_bits')
 z=sub(z,("work12/'signs'/i.zfill(3)/'phase.bin'],cwd=root","work12/'signs'/i.zfill(3)/'phase.bin',wk/'keys'/i.zfill(3)],cwd=root"),(" v=snapshot[i];", """ q=next(z for z in tab16('keys_check') if z['i']==i)
 assert sha(wk/'keys'/i.zfill(3)/'missing')==q['new']and sha(d5/'bvi'/i.zfill(3)/'sample.extra')==q['old']and q['src']==a['source']
 v=snapshot[i];"""))
 put(lab16/'charge16.py',z)
if __name__=='__main__':replay();charge()
