from port10 import *
def outputs():
 s=names(new(src('sites9.cpp'))).replace('"flat9.hpp"','"flat10.hpp"\n#include "integer9.hpp"')
 s=sub(s,('Reader8<true> old;old.load(root);','edge7::Host9<false,false> old;old.boot(root);'))
 put(lab10/'sites10.cpp',s)
 z=names(new(src('measure9.py'))).replace('tab8=tab9;save8=save9','tab8=tab10;save8=save10')
 put(lab10/'measure10.py',z)
 z=names(new(src('audit9.py'))).replace('from seal9 import modes','from freeze10 import models as modes').replace('tab9(','tab10(').replace('tab8(','tab9(').replace('save9(','save10(').replace('work9/','work10/').replace('pub9/','pub10/').replace("else a['host']","else a['model']").replace("'Edge4'","'Flow4'")
 put(lab10/'audit10.py',z)
 z=new(src('size9.py')).replace("('08',work8,['Read08','obj/core.o']),('09',work9,['Read10','obj/core.o'])","('09',work9,['Read09','obj/core.o']),('10',work10,['Read10','obj/core.o'])").replace("save9(","save10(")
 put(lab10/'size10.py',z)
if __name__=='__main__':outputs()

