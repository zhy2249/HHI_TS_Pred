from twentyeight import *
from make13 import stamp
def raw():
 prior=(lab26/'replay26.cpp').read_text()
 s=prior[:prior.index('#include "joined24.hpp"')]+'''#include "fwd28.hpp"
struct Machine{
 route21::Tape tape;
 fwd28::Model base;
 fwd28::Carry h;
 int last=-1;
 Machine(const string&root){
  base.load(root+"/path28/work/Raw28.bin",STAMP);
 }
 void reset(unsigned,int){h.reset();last=-1;}
 int next(int id,const Event&e,const Side&,int n){
  last=-1;
  if(e.role==37)return 512;
  if(id==65535)return e.u;
  if(id==567)return e.r;
  if(id!=0xd6f0)throw runtime_error("unexpected model");
  int g=st2::family[e.c],sub=prior16::task(g,e.role),left=0,right=0;
  auto*q=(prior16::obtain[g]?tape.data->extra:tape.data->kept).v.data()+tape.offset[n];
  for(int i=0;i<prior16::width[g];i++){
   if(q[i]==255)continue;
   int j=tape.t.start[g]+i;
   int a=tape.model[0][j][q[i]];
   int v=tape.t.rows[j].bias+tape.t.rows[j].m[sub]*a;
   if(tape.signs.mask[g][i]<0)right+=v;else left+=v;
  }
  last=e.c;
  return h.predict(base.get(last),e.u,clamp(left+right,-192,192),clamp(left-right,-192,192));
 }
 void update(int id,int y){if(last>=0)h.apply(base.get(last),y);}
};
'''.replace('STAMP',stamp(work28/'Raw28.bin'))
 a=prior[prior.index('int main('):]
 a=a.replace('65535,567,0xd6b4,0xd6d1,0xd6d2,0xd6d3,0xd6d4','65535,567,0xd6f0').replace('mid[7]','mid[3]').replace('double score[7]','double score[3]').replace('digest[7]','digest[3]').replace('payload[7]','payload[3]').replace('ep[7]','ep[3]').replace('epmove[7]','epmove[3]').replace('k<7;k++','k<3;k++')
 a=a.replace('Machine m(argv[2],argv[4]);','Machine m(argv[2]);').replace('m.direct.load12(argv[5],f,side);assert(m.direct.count.size()==1+size_t(item.frames));','')
 a=a.replace('m.enter(t,id);','').replace(',side[t]),',',side[t],t),').replace(',side[t]);assert',',side[t],t);assert').replace('if(id!=65535&&id!=567)assert(m.a==m.direct.count.at(runs));','')
 put(lab28/'path28.cpp',s+a)
if __name__=='__main__':raw()
