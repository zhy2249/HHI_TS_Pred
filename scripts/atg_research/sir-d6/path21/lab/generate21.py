from twentyone import *
def gen():
 head=(lab18/'run18.hpp').read_text()
 s=head.replace('namespace direct18{','#include "income21.hpp"\nnamespace dual21{\nusing namespace direct18;\nusing namespace share21;\nstruct Params{int32_t lane[147][W21];};')
 s=s.replace(' int token=',r''' const Params* rule=nullptr;const run16::Tape* source=nullptr;size_t pos=0;
 int control=0,lead=0;
 inline int response(int where,const int*z,int k)const{
  const auto*w=rule->lane[where];
  int64_t a=0;for(int i=0;i<k;i++)a+=int64_t(w[i])*z[i];
  return int(clamp<int64_t>(a,-262144,262144));
 }
 inline void adjust(const Event&e){
  control=0;lead=0;if(role==37||!rule)return;
  int g=st2::family[e.c],n=8+prior16::width[g];
  list21 word21{};word21.build(*source,g,role,pos);
  assert(amount==word21.sum);
  int x[W21]={1,amount,fix3::scaleof(e.u),stage,value9(0),int(word.r)-e.u,correction,2*int(e.u)-511};
  for(int k=8;k<n;k++)x[k]=word21.terms[k-8];
  lead=response(role,x,n);control=0;
  for(int t=0;t<2;t++)feedback[t]=response(49+2*role+t,x,n);
 }
 int feedback[2]{};
 int token=''')
 s=s.replace('  int z0=amount*4096+delta*16384+tail;','  adjust(e);\n  int z0=clamp(amount*4096+delta*16384+tail+addr14::rd(lead*5909,10),-96*16384,96*16384);')
 s=s.replace('if(!hist.ongoing)net.template write<Speed>(state,word,feed,y,value9(y),token&511);','''if(!hist.ongoing){
   int v=value9(y);
   if(role!=37&&rule)v=clamp(v+addr14::rd(feedback[y],10),-128,128);
   net.template write<Speed>(state,word,feed,y,v,token&511);
  }''')
 s=s.replace(' int query(const Event&e,const Side&s){',' int query(const Event&e,const Side&s){\n  Base::pos=idx++;').replace(' void baseReset(){',' size_t idx=0;\n void baseReset(){')
 put(lab21/'dual21.hpp',s)
if __name__=='__main__':gen()
