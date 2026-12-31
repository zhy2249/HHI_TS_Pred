from ten import *
def sub(s,*arg):
 for a,b in arg:
  assert a in s,a
  s=s.replace(a,b)
 return s
def src(k):return (lab9/k).read_text()
def new(s):
 return s.replace('from nine import *','from ten import *').replace('wk=work9;dist=pub9;srcdir=lab9;take=tab9;export=save9;tb=tb9','wk=work10;dist=pub10;srcdir=lab10;take=tab10;export=save10;tb=tb10').replace('path9/tables/','path10/tables/').replace('replay9','replay10').replace('Read09','Read10').replace('D6-09','D6-10')
def names(s):
 return s.replace('Flow4','Scale4').replace('Flow8','Scale8').replace('Proj4','Flow8')
def codes(s):
 for a,b in [('689','68a'),('659','65a'),('688','689')]:
  s=s.replace('0xd'+a,'0xd'+b).replace('0xD'+a,'0xD'+b.upper())
 return s
def generate():
 for k in ['integer','flat']:
  z=src(k+'9.hpp').replace('string tag=Tiny?"F4":"F8";tag+=Pair?"1":"0";','static_assert(!Pair);string tag=Tiny?"V2":"V8";').replace('root+"/path9/work/"+tag','root+"/path10/work/"+tag')
  put(lab10/(k+('10p.hpp'if k=='integer'else '10.hpp')),z)
 z=src('match9.cpp').replace('integer9.hpp','integer10p.hpp').replace('flat9.hpp','flat10.hpp')
 put(lab10/'match10.cpp',names(new(z)))
 z=names(codes(new(src('bounds9.py')))).replace('work9','work10').replace('save9','save10').replace('F40','V2').replace('F80','V8')
 put(lab10/'bounds10.py',z)
 z=codes(new(src('replay9.cpp'))).replace('flat9.hpp','flat10.hpp').replace('path8::Reader8<true> anchor','edge7::Flat9<false,false> anchor').replace('anchor.load(path);','anchor.boot(path);anchor.net.read9(path+"/path9/work/F80.dat",0);')
 put(lab10/'replay10.cpp',z)
 z=codes(new(src('decoder9.cpp'))).replace('flat9.hpp','flat10.hpp')
 put(lab10/'decoder10.cpp',z)
 z=names(codes(new(src('build9.py')))).replace('decoder9.cpp','decoder10.cpp').replace('Stage9VLC','Stage10VLC').replace('F40.dat','V2.dat').replace('F80.dat','V8.dat').replace("'-I'+str(root/'path8/lab')","'-I'+str(lab9),'-I'+str(root/'path8/lab')")
 put(lab10/'build10.py',z)
 z=names(codes(new(src('charge9.py')))).replace('path8/tables/bvi_bits','path9/tables/bvi_bits').replace("startswith('Flow')","startswith('Scale')")
 put(lab10/'charge10.py',z)
if __name__=='__main__':generate()
