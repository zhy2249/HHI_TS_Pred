from eleven import *
def sub(s,*arg):
 for a,b in arg:
  assert a in s,a
  s=s.replace(a,b)
 return s
def src(k):return (lab10/k).read_text()
def new(s):
 return s.replace('from ten import *','from eleven import *').replace('wk=work10;dist=pub10;srcdir=lab10;take=tab10;export=save10;tb=tb10','wk=work11;dist=pub11;srcdir=lab11;take=tab11;export=save11;tb=tb11').replace('replay10','replay11').replace('Read10','Read11').replace('D6-10','D6-11')
def names(s):return s.replace('Scale4','Pulse4').replace('Scale8','Pulse8').replace('Flow8','Scale8').replace('Flow4','Scale4')
def codes(s):
 for a,b in [('68a','68b'),('65a','65b'),('689','68a')]:s=s.replace('0xd'+a,'0xd'+b).replace('0xD'+a.upper(),'0xD'+b.upper())
 return s
def generate():
 z=codes(new(src('replay10.cpp')))
 z=sub(z,('flat10.hpp','pulse11.hpp'),('edge7::Flat9<false,false>','pulse11::Large'),('edge7::Flat9<true,false>','pulse11::Light'),('anchor.boot(path);anchor.net.read9(path+"/path9/work/F80.dat",0);','anchor.prepare(path);'),('wide.boot(path);light.boot(path);','wide.prepare(path);light.prepare(path);'),('if(method==0xd68a)return anchor.query(e,z);','if(method==0xd68a){anchor.query(e,z);return anchor.record;}'))
 put(lab11/'replay11.cpp',z)
 z=codes(new(src('decoder10.cpp')))
 z=sub(z,('flat10.hpp','pulse11.hpp'),('edge7::Flat9<false,false>','pulse11::Large'),('edge7::Flat9<true,false>','pulse11::Light'),('m8->boot(".",Y8_CHECK,P8_CHECK,Q4_CHECK);','m8->prepare(".",Y8_CHECK,P8_CHECK,Q4_CHECK,S8_CHECK);'),('m4->boot(".",Y4_CHECK,P8_CHECK,Q4_CHECK);','m4->prepare(".",Y4_CHECK,P8_CHECK,Q4_CHECK,S4_CHECK);'),('m8->edge7::DirectEngine<false,false>::begin(q)','m8->enter(q)'),('m4->edge7::DirectEngine<true,false>::begin(q)','m4->enter(q)'))
 put(lab11/'decoder11.cpp',z)
 z=codes(new(src('make10.py'))).replace('"Scale8":"Scale4"','"Pulse8":"Pulse4"')
 z=sub(z,('decoder10.cpp','decoder11.cpp'),('Stage10VLC','Stage11VLC'),("'-I'+str(lab9)","'-I'+str(lab10),'-I'+str(lab9)"),("stamp(wk/'V2.dat')","stamp(work10/'V2.dat')"),("stamp(wk/'V8.dat')","stamp(work10/'V8.dat'),'-DS8_CHECK='+stamp(wk/'S00_8.dat'),'-DS4_CHECK='+stamp(wk/'B10_8.dat')"),(" print('Read11',"," for dest in [wk/'Read11',*objs]:\n  with dest.open('rb')as fh:os.fsync(fh.fileno())\n print('Read11',"))
 put(lab11/'make11.py',z)
 z=names(codes(new(src('charge10.py')))).replace('path9/tables/bvi_bits','path10/tables/bvi_bits').replace("startswith('Scale')","startswith('Pulse')")
 put(lab11/'charge11.py',z)
if __name__=='__main__':generate()
