from sixteen import *
def build():
 z=(lab16/'fusion16.hpp').read_text()
 z=z.replace('  auto &v=e10::oddsRatio[k];int l=(2*u+1)*v.num;','''  if(k<0||k>96){
   int unit=k<0?-48:48;auto&pr=e10::oddsRatio[k-unit];
   uint64_t l=(2*u+1)*pr.num,r=(1023-2*u)*pr.den;
   if(k<0)r*=8;else l*=8;
   den=l+r;uint64_t num=l*512;
   int y=num/den;rem=2*int(num-y*den)-den;
   return y;
  }
  auto &v=e10::oddsRatio[k];int l=(2*u+1)*v.num;''')
 z=z.replace('   t=clamp(t,-48*16384,48*16384);','   if(!(kind&64))t=clamp(t,-48*16384,48*16384);')
 z=z.replace('   if(kind&8)return row=unrounded(e.u,4*step);','''   if((kind&8)||std::abs(step)>48)return row=unrounded(e.u,4*step);''')
 z=z.replace('  if(q==512||!(Base::kind&8))return project11(q,step);','''  if(q==512||!(Base::kind&8))return project11(q,step);''')
 put(lab16/'extended16.hpp',z)
 put(lab16/'moreio16.hpp',(lab16/'fusionio16.hpp').read_text().replace('fusion16.hpp','extended16.hpp'))
 s=(lab16/'fusion16.cpp').read_text().replace('fusionio16.hpp','moreio16.hpp')
 s=s.replace('   q=clamp(u+s1+s2,0,511);','''   q=clamp(u+s1+s2,0,511);
   if(mode&128){
    int term=dl*dl;
    // third and fourth order terms, using Q14 for the probability
    int third=int((int64_t(s1)*term*(1048576-6*v)+(1LL<<47)*3)/(6LL<<46));
    // Signed nearest; here the error is only used for coarse classification.
    if(s1*(1048576-6*v)<0)third=int((int64_t(s1)*term*(1048576-6*v)-(3LL<<46))/(6LL<<46));
    q=clamp(u+s1+s2+third,0,511);
   }
   if((mode&256)&&abs(du)>10)q=prior16::predict(e.u,score);'''.replace('+(1LL<<47)*3','+(3LL<<46)'))
 s=s.replace('for(int n:{0,1,2,3,4,5,6,7,8,15,23,39})','for(int n:{0,68,69,70,71,79,87,215,343,471})')
 put(lab16/'extended16.cpp',s)
if __name__=='__main__':build()
