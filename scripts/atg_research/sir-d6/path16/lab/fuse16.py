from sixteen import *
from port12 import sub
def build():
 z=(lab15/'arc15.hpp').read_text()
 z=sub(z,(' int token=0;', ''' int token=0,amount=0,kind=0,first=0,delta=0,fine=0,residue=0,rem=0,den=1;
 inline int unrounded(unsigned u,int t){
  int k=(t+194)>>2;
  auto &v=e10::oddsRatio[k];int l=(2*u+1)*v.num;
  den=l+(1023-2*int(u))*v.den;
  int z=l*512;int y=z/den;
  rem=2*(z-y*den)-den;
  return y;
 }'''),
 ('  int tick=clamp(int(rnd(_mm_cvtsi128_si32(a),14)),-48,48);','''  int exact=_mm_cvtsi128_si32(a);int tick=clamp(int(rnd(exact,14)),-48,48);
  fine=clamp(exact,-48*16384,48*16384)-tick*16384;'''),
 ('  return row=code3(word.r,last.step+act+advance);','''  int total=last.step+act+advance;
  delta=clamp(total,-48,48);residue=0;rem=0;den=1;
  int second=(kind&2)&&abs(total)<48?fine:0;
  if(role==37){
   residue=second;
   return row=code3(word.r,delta);
  }
  int f=(kind&1)?(amount-4*first)*4096:0;
  if(kind&4){
   int t=clamp((kind&1)?amount:4*first,-192,192)*4096+delta*16384+second;
   t=clamp(t,-48*16384,48*16384);int step=(t+8192)>>14;residue=t-step*16384;
   if(kind&8)return row=unrounded(e.u,4*step);
   return row=code3(e.u,step);
  }
  residue=second+f;
  return row=(kind&8)?unrounded(word.r,4*delta):code3(word.r,delta);'''),
 ('  return project11(q,clamp(up11(sum,8),-4096,4096));','''  int step=clamp(up11(sum,8)+((Base::residue+32)>>6),-4096,4096);
  if(q==512||!(Base::kind&8))return project11(q,step);
  int p0=2*q+1,scale=(p0*(1024-p0)+8)>>4;
  int off=int(int64_t(Base::rem)*(1<<23)/Base::den);
  return clamp(q+up11(up11(step*355,4)*scale+off,24),0,511);'''))
 # Expose the integer-valued total before the first rounding.
 z=sub(z,('  t=e.role==37?37+epkind(s.line):e.role;', '''  Base::amount=clamp(Base::amount,-192,192);Base::first=(Base::amount+2)>>2;
  t=e.role==37?37+epkind(s.line):e.role;'''))
 put(lab16/'fusion16.hpp',z)
def driver():
 z=(lab16/'fit16.cpp').read_text()
 z=sub(z,('void test(const Batch&d,const Teacher&teacher,const Model16&key,ostream&out){','void test(const Batch&d,const Teacher&teacher,const Model16&key,int mode,ostream&out){'),
 ('Small15 p;p.prepare(".");','Small15 p;p.prepare(".");p.kind=mode;'),
 ('int score=key.eval(teacher,g,t,a);int q=prior16::predict(e.u,score);','''int score=key.eval(teacher,g,t,a);p.amount=score;int q=prior16::predict(e.u,score);
  int du=clamp((clamp(score,-192,192)+2)>>2,-48,48),u=e.u;
  if(mode&16){
   int x=2*u+1;
   // Quadratic Taylor surrogate for direction classification. Accurate reference still used for charging.
   int v=x*(1024-x);
   int dl=du*355;
   int s1=int((int64_t(v)*dl+(1<<23))>>24);
   int s2=int((int64_t(s1)*dl*(512-x)+(1<<22))>>23);
   q=clamp(u+s1+s2,0,511);
  }
  if(mode&32)q=clamp(e10::parallel(u,du*4),0,511);'''),
 ("<<key.name<<','","<<key.name<<'_'<<mode<<','"),
 ('for(auto&key:m)test(d,t,key,z);','for(auto&key:m)for(int n:{0,1,2,3,4,5,6,7,8,15,23,39})test(d,t,key,n,z);'))
 put(lab16/'fusion16.cpp',z)
 put(lab16/'fusionio16.hpp',(lab16/'observe16.hpp').read_text().replace('arc15.hpp','fusion16.hpp'))
 put(lab16/'fusion16.cpp',z.replace('observe16.hpp','fusionio16.hpp'))
if __name__=='__main__':build();driver()
