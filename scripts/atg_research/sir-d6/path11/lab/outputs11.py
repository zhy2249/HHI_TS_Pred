from port11 import *
def outputs():
 s=names(new(src('sites10.cpp'))).replace('"flat10.hpp"','"pulse11.hpp"').replace("integer9.hpp","integer10p.hpp")
 s=sub(s,('edge7::Flat9<!wide,false> p;p.boot(root);','pulse11::Decoder<!wide> p;p.prepare(root);'),('path10/tables/','path11/tables/'),('double bits=0,early=0;','double bits=0,early=0;int active=0,publishes=0,polar=0;'),('  if(start&&live){','  t.active+=live;t.publishes+=live&&p.adapt.count[p.t]==3;t.polar+=live&&q!=p.record;\\n  if(start&&live){'.replace('\\n','\n')),("<<u.early<<','<<before","<<u.early<<','<<u.active<<','<<u.publishes<<','<<u.polar<<','<<before"),('gain,initial,old,new','gain,initial,active,publishes,polar,old,new'))
 put(lab11/'sites11.cpp',s)
 s=names(new(src('measure10.py'))).replace('tab8=tab10;save8=save10','tab8=tab11;save8=save11').replace('mix sat','mix sat active publishes polar')
 put(lab11/'measure11.py',s)
 s=names(new(src('audit10.py'))).replace('from freeze10 import models','from seal11 import models').replace('tab10(','tab11(').replace('tab9(','tab10(').replace('save10(','save11(').replace('work10/','work11/').replace('pub10/','pub11/')
 s=s.replace("reader=w['decoder']","parent=catalogs[k.replace('Pulse','Scale')]['model'] if k in modes else '',reader=w['decoder']")
 a=s.index('  v=next(t for t in sizes');b=s.index('  sizes.append(v)',a)
 s=s[:a]+'''  v=next(t for t in sizes if t['label']==k.replace('Pulse','Scale')).copy()
  w=(work11/(modes[k][0]+'.dat')).stat().st_size
  # Charge the base 321 B even though the bank-free profile can eventually drop some auxiliary constants.
  v.update(label=k,weights=int(v['weights'])+w,fixed=int(v['fixed'])+w,other_history=int(v['other_history'])+6272+49-(1064 if k=='Pulse4'else 0),object_extra=z[0]['object'])
  assert int(z[0]['engine'])==9632
'''+s[b:]
 put(lab11/'audit11.py',s)
 s=new(src('size10.py')).replace("('09',work9,['Read09','obj/core.o']),('10',work10,['Read11','obj/core.o'])","('10',work10,['Read10','obj/core.o']),('11',work11,['Read11','obj/core.o'])").replace('save10(','save11(')
 put(lab11/'size11.py',s)
if __name__=='__main__':outputs()

