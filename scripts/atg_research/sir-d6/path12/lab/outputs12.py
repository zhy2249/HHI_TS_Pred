from port12 import *
def gen():
 z=names(new(src('audit11.py'))).replace('seal11','seal12').replace('tab11(','tab12(').replace('tab10(','tab11(').replace('save11(','save12(').replace('pub11/','pub12/').replace("k.replace('Pulse','Scale')","k.replace('Axis','Pulse')")
 z=z.replace("sha(work11/(modes[k][0]+'.dat'))","sha(lab12/'priors12.hpp')")
 a=z.index('  w=(work11/');b=z.index('  sizes.append',a)
 z=z[:a]+'''  # One 4x6x2 int16 prior plus up to six pairs of signed 8-bit offsets.
  static=96+2*modes[k][1]
  v.update(label=k,weights=int(v['weights'])+static,fixed=int(v['fixed'])+static,other_history=int(v['other_history'])+int(z[0]['signed_object'])+64,object_extra=z[0]['object'])
'''+z[b:]
 put(lab12/'audit12.py',z)
 z=new(src('size11.py')).replace("('10',work10,['Read10','obj/core.o']),('11',work11,['Read12','obj/core.o'])","('11',work11,['Read11','obj/core.o']),('12',work12,['Read12','obj/core.o'])").replace('save11(','save12(')
 put(lab12/'size12.py',z)
if __name__=='__main__':gen()

