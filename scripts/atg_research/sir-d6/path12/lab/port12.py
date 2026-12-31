from twelve import *
def sub(s,*arg):
 for a,b in arg:
  assert a in s,a;s=s.replace(a,b)
 return s
def src(k):return (lab11/k).read_text()
def new(s):
 return s.replace('from eleven import *','from twelve import *').replace('wk=work11;dist=pub11;srcdir=lab11;take=tab11;export=save11;tb=tb11','wk=work12;dist=pub12;srcdir=lab12;take=tab12;export=save12;tb=tb12').replace('replay11','replay12').replace('Read11','Read12').replace('D6-11','D6-12')
def names(s):return s.replace('Pulse4','Axis4').replace('Pulse8','Axis8').replace('Scale8','Pulse8').replace('Scale4','Pulse4')
def codes(s):
 for a,b in [('68b','68c'),('65b','65c'),('68a','68b')]:s=s.replace('0xd'+a,'0xd'+b).replace('0xD'+a.upper(),'0xD'+b.upper())
 return s
def generate():
 z=codes(new(src('replay11.cpp')))
 z=sub(z,('#include "pulse11.hpp"','#include "spatial12.hpp"\n#include "positions12.hpp"'),('pulse11::Large wide;','extension12::Large wide;'),('pulse11::Light light;','extension12::Light light;'),(' int now=0;', ' positions12::Prepared direct;\n size_t a=0;\n int now=0;'),('void reset(unsigned begin){','void reset(unsigned begin,int f){\n  a=direct.count.at(f);'),('if(method==0xd68b){anchor.query(e,z);return anchor.record;}','''if(method==0xd68b)return anchor.query(e,z);
  if(e.role==37&&(z.line==4160||z.line==4648)){
   auto r=direct.v.at(a++);
   if(method==0xd68c)r.feed(wide);else r.feed(light);
  }'''),('assert(argc==5)','assert(argc==6)'),('string stem=argv[3];','string stem=argv[3];m.direct.load12(argv[5],f,side);assert(m.direct.count.size()==1+size_t(item.frames));'),('m.reset(i);','m.reset(i,runs-1);'),('   rd.end();','   if(id==0xd68c||id==0xd65c)assert(m.a==m.direct.count.at(runs));\n   rd.end();'))
 put(lab12/'replay12.cpp',z)
 z=codes(new(src('decoder11.cpp')))
 z=sub(z,('#include "pulse11.hpp"','#include "spatial12.hpp"\n#include "visible12.hpp"'),('pulse11::','extension12::'),('  offset=0;width=1;'if '  offset=0;width=1;'in z else ' offset=0;width=1;', ' offset=0;width=1;sign12={};'),('int bypass(){','''int bypass(){
 if(origin6::address==4160||origin6::address==4648){
  if(m8)sign12.feed(*m8);else sign12.feed(*m4);
 }'''))
 put(lab12/'decoder12.cpp',z)
 z=codes(new(src('make11.py'))).replace('"Pulse8":"Pulse4"','"Axis8":"Axis4"')
 z=sub(z,('decoder11.cpp','decoder12.cpp'),('Stage11VLC','Stage12VLC'),("'-I'+str(lab10)","'-I'+str(lab11),'-I'+str(lab10)"),("stamp(wk/'S00_8.dat')","stamp(work11/'S00_8.dat')"),("stamp(wk/'B10_8.dat')","stamp(work11/'B10_8.dat')"),(" put(wk/'TagNode.cpp'",''' from insert12 import insert12
 tag=insert12(tag)
 put(wk/'TagNode.cpp' '''))
 put(lab12/'make12.py',z)
 z=names(codes(new(src('charge11.py')))).replace('path10/tables/bvi_bits','path11/tables/bvi_bits').replace("startswith('Pulse')","startswith('Axis')")
 z=sub(z,("i.zfill(3)/'node.data']","i.zfill(3)/'node.data',wk/'signs'/i.zfill(3)/'phase.bin']"),("  v.update(total=", "  v.update(vsPulse4=100*(int(known[i,'Pulse4']['bits'])-v['bits'])/den,total="),("['total','vs567','vsPulse8','ideal','vsA4'],['label']","['total','vs567','vsPulse8','vsPulse4','ideal','vsA4'],['label']"))
 put(lab12/'charge12.py',z)
if __name__=='__main__':generate()
