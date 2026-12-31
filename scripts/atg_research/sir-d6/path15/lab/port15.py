from fifteen import *
from port12 import sub
def src(k):return (lab13/k).read_text()
def new(z):return z.replace('from thirteen import *','from fifteen import *').replace('wk=work13;dist=pub13;srcdir=lab13;take=tab13;export=save13;tb=tb13','wk=work15;dist=pub15;srcdir=lab15;take=tab15;export=save15;tb=tb15').replace('Read13','Read15').replace('replay13','replay15').replace('D6-13','D6-15')
def names(z):return z.replace('PrismH','Arc512').replace('PrismS','Arc384').replace('Axis8','PrismS').replace('Axis4','PrismH')
def codes(s):
 for a,b in [('68d','68f'),('65d','65f'),('68c','65d')]:
  s=s.replace('0xd'+a,'0xd'+b).replace('0xD'+a.upper(),'0xD'+b.upper())
 return s
def generate():
 z=codes(new(src('replay13.cpp')))
 z=sub(z,('#include "prism13.hpp"','#include "prism13.hpp"\n#include "arc15.hpp"'),('prism13::Strong wide;','edge7::Large15 wide;'),('prism13::Compact light;','edge7::Small15 light;'),('extension12::Large anchor;','prism13::Compact anchor;'))
 put(lab15/'replay15.cpp',z)
 z=codes(new(src('decoder13.cpp')))
 z=sub(z,('prism13.hpp','arc15.hpp'),('prism13::Strong','edge7::Large15'),('prism13::Compact','edge7::Small15'),('Y8_CHECK,P8_CHECK,Q4_CHECK,S8_CHECK,H13_CHECK','H15_CHECK,P8_CHECK,Q4_CHECK,S8_CHECK'),('Y8_CHECK,P8_CHECK,Q4_CHECK,S8_CHECK,L13_CHECK','L15_CHECK,P8_CHECK,Q4_CHECK,S8_CHECK'))
 put(lab15/'decoder15.cpp',z)
 z=codes(names(new(src('make13.py'))))
 z=sub(z,('decoder13.cpp','decoder15.cpp'),('Stage13VLC','Stage15VLC'),("'-I'+str(lab12)","'-I'+str(lab14),'-I'+str(lab13),'-I'+str(lab12)"),("'-DL13_CHECK='+stamp(wk/'atom3.dat'),'-DY8_CHECK='+stamp(work10/'V8.dat')","'-DL15_CHECK='+stamp(wk/'Arc384.dat')"),("'-DH13_CHECK='+stamp(wk/'atom13.dat')","'-DH15_CHECK='+stamp(wk/'Arc512.dat')"))
 put(lab15/'make15.py',z)
 z=codes(names(new(src('charge13.py')))).replace('path12/tables/bvi_bits','path13/tables/bvi_bits')
 put(lab15/'charge15.py',z)
if __name__=='__main__':generate()
