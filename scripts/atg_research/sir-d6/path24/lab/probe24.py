from twentyfour import *
def start():
 v=(lab23/'link23.hpp').read_text().replace('namespace link23{','#include "route24.hpp"\nnamespace probe24{')
 v=v.replace(' int secondary=0;',' int mode=0,mask=0,prior=0,sub=0;int secondary=0;')
 v=v.replace('raw=e.u;role=e.role;bool repeat=hist.ongoing;',r'''raw=e.u;role=e.role;bool repeat=hist.ongoing;
  prior=e.r;sub=role==37?prior:route24::step24(e.u,amount,mode);
  int ar=(mask&4)?sub:prior;''')
 v=v.replace('reg=role==31?min(6,int(e.r)/72)','reg=role==31?min(6,ar/72)')
 v=v.replace('  hist.part=s.val[12];',r'''  hist.part=s.val[12];
  int d0=int(sub)-e.u;
  const int g0=min(7,len(abs(d0)))+8*(d0<0);
  if(role!=37){
   if(mask&1)word.grade=g0;
   if(mask&2)word.band=sub>>4;
   if(mask&16)word.r=sub;
  }''')
 v=v.replace('correction=role==37?0:fix3::scaleof(word.r)-fix3::scaleof(e.u);','''correction=role==37?0:(mask&64)?fix3::scaleadd(route24::raw_step(amount)):fix3::scaleof((mask&8)?sub:prior)-fix3::scaleof(e.u);''')
 v=v.replace('int act=filter.read(word,e,s,tag,repeat,tick,advance);',r'''Atom ev=word;
  if(role!=37){
   int a=mask&32?sub:prior;
   ev.band=a>>4;
   const int b=a-e.u;
   ev.grade=min(7,len(abs(b)))+8*(b<0);
  }
  int act=filter.read(ev,e,s,tag,repeat,tick,advance);''')
 put(lab24/'probe24.hpp',v)
if __name__=='__main__':start()
