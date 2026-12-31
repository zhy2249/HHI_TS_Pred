from eight import *
def gen():
 z=(lab8/'bare8.hpp').read_text()
 z=z.replace('#include "engine7.hpp"','#include "route8.hpp"').replace('struct PlainBody{','struct EngineBody8{').replace('PlainBody','EngineBody8').replace('template<int Pay,int Rule,bool Cascade,bool Direct,bool Track>','template<class Policy,bool Track=true>').replace('struct Probe8: EngineBody8{','struct Joined: EngineBody8{\n Policy filter;')
 z=z.replace(' EngineBody8::reset();edge.reset', ' filter.reset();EngineBody8::reset();edge.reset').replace('edge.begin<Rule>', 'edge.begin<0>').replace('edge.push<Rule>', 'edge.push<0>')
 z=z.replace('inline int query(const Event&e,const Side&s,int advance){','template<class Policy>inline int query8(const Event&e,const Side&s,int advance,int tag,Policy&filter){')
 z=z.replace('  return row=code3(word.r,last.step+hist.shift+advance);','  int act=filter.read(word,e,s,tag,repeat,last.step,advance);\n  return row=code3(word.r,last.step+act+advance);')
 a=z.index('  int inc=(Pay');b=z.index('  int r=q;',a)
 z=z[:a]+'''  int inc=(t==37||t==38)?0:edge.read(t,map);
  int q=EngineBody8::query8(e,s,inc,t,filter);
'''+z[b:]
 a=z.index('  if(Pay==1');b=z.index('  return r;',a)
 z=z[:a]+z[b:]
 z=z.replace('  EngineBody8::commit(y);','  EngineBody8::commit(y);\n  if(!word.pass())filter.write(row,record,y,hist.ongoing);')
 put(lab8/'engine8.hpp',z)
if __name__=='__main__':gen()
