from twenty import *
def install():
 s=(lab18/'run18.hpp').read_text().replace('namespace direct18{','#include "observer20.hpp"\nnamespace link20{\nusing namespace direct18;')
 s=s.replace(' int token=',''' const probe20::Linear20* model=nullptr;
 uint64_t mask=0;
 bool hidden=false;
 int token=''')
 s=s.replace('  token=net.alias[word.id];','''  if(hidden){
   probe20::Input20 signal;signal.fill(e,feed,state.h,z);
   amount=model?(*model)(signal,role):0;
   word.r=prior16::predict(e.u,amount);
   word.band=word.r>>4;int diff=int(word.r)-e.u;
   word.grade=min(7,len(abs(diff)))+8*(diff<0);
  }
  token=net.alias[word.id];''')
 s=s.replace(' int query(const Event&e,const Side&s){',''' int query(Event e,const Side&s){
  Base::hidden=e.role!=37&&(Base::mask>>e.role&1);
  if(Base::hidden){e.r=e.u;Base::amount=0;}''')
 assert 'Base::hidden' in s and 'signal.fill' in s
 put(lab20/'link20.hpp',s)
if __name__=='__main__':install()
