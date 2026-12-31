from four import *
def make():
 d=root/'path3/lab'
 s=(d/'adapt.hpp').read_text().replace('path3/work','path4/work')
 s=s.replace('Vec feed,first,second;','Vec feed,first,second,tail;')
 s=s.replace('  for(int i=1;i<F;i++)c.ctx.add(x[v.in(i)]);','''  for(int i=1;i<6;i++)c.ctx.add(x[v.in(i)]);
  c.tail=x[v.in(6)];for(int i=7;i<F;i++)c.tail.add(x[v.in(i)]);
  c.ctx.add(c.tail);
  auto&k=factors[variant];''')
 s=s.replace('struct Model{','''struct Qmix{float b,a,u;};
constexpr Qmix factors[]={{0,0,0},{.0625f,.0625f,0},{0,.125f,0},{.125f,0,0},{0,0,.125f},{.25f,.25f,0}};
inline float signum(int j){return (j&1)?-1.f:1.f;}
struct Model{''')
 s=s.replace('y+=c.dir.z[j]*c.ctx.z[j];','''float v0=k.b*c.feed.z[j]+k.a*c.old.z[j]+k.u*c.tail.z[j];
   y+=(c.dir.z[j]+signum(j)*v0)*c.ctx.z[j];''')
 s=s.replace('(variant==0||variant==2||variant==3)?0:c.first.z[j]','c.first.z[j]').replace('variant>=2?c.second.z[j]*c.coef:0','c.second.z[j]*c.coef').replace('(variant==2||variant==5)?c.dir.z[j]:c.feed.z[j]','c.feed.z[j]')
 s=s.replace('Vec key,dir,gate,val,d1,d2;', 'Vec key,dir,gate,val,d1,d2,tail;\n  auto&k=factors[variant];')
 s=s.replace('const bool bias=variant==1||variant==4||variant==5;', 'const bool bias=true;').replace('const bool read=variant==2||variant==5;', 'const bool read=false;')
 a=s.index('   float back=c.err');b=s.index('   dir.z[j]=',a)
 s=s[:a]+'''   float base=k.b*c.feed.z[j]+k.a*c.old.z[j]+k.u*c.tail.z[j];
   float back=c.err*(c.dir.z[j]+signum(j)*base);
   float mul=c.err*signum(j)*c.ctx.z[j];
   adj.z[j]=back+k.a*mul+a*adj.z[j];
   key.z[j]=back+k.b*mul+to*(f+g);
   tail.z[j]=key.z[j]+k.u*mul;
'''+s[b:]
 s=s.replace('if(variant==1||variant==4||variant==5)push','push').replace('if(variant>=2)push','push').replace('i++)push(e.in(i),key);','i++)push(e.in(i),i<6?key:tail);')
 put(srcdir/'quad.hpp',s)
 for f in ['train','score']:
  s=(d/('j'+f+'.cpp')).read_text().replace('adapt.hpp','quad.hpp').replace('path3/','path4/').replace('tables/J','tables/Q').replace('"J"+','"Q"+')
  put(srcdir/('q'+f+'.cpp'),s)
 put(srcdir/'qview.py',(d/'adapt_view.py').read_text().replace('from proj','from four'))
if __name__=='__main__':make();compile4("qtrain");compile4("qscore")
