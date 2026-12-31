#include "scores.hpp"
struct Point1{
 int frame=-1;float grad=0,h=0;
};
int main(int argc,char**argv){
 setup();int nf=define();string name=argv[1];ofstream out("tables/"+name+".csv");header(out);
 for(auto&s:segments)if(s.title<4){
  Program reader;reader.read("wide"+to_string(s.title));
  vector<string>tags;
  constexpr int dim=20;int maxid=NT*256;
  vector<Point1> state(dim*maxid);
  for(int i=0;i<dim;i++)for(int h:{8,48,200})tags.push_back("e"+to_string(i)+"p"+to_string(h));
  tags.push_back("parent");
  Table0 acc(tags);
  stream(s,[&](const Record&e,const Bus&b){
   int a=e.task,c=e.t&2047,u=e.r,v=e.b,y=e.t>>11,g=dir0[a];
   int change=turn(v-u),z=v>>6,fr=e.fr;
   U key[NF];build(e,b,key);int d=0;
   const auto&taps=reader.tab[a][1];for(auto&tap:taps)d+=tap.v[key[tap.k]];
   const int p1=odds(v,(d>=0?d+1:d-1)/2);
   int prior[dim]={0,g,a,c,a*8+z,a*8+change,a*64+8*z+change,c*4+(v>>7),a*16+(b.history&15),
    a*8+min(7,int(e.lw+e.lh)/2),a*16+int(e.mode%4)*4+min(3,int(e.skip)),
    a*32+int(b.h[0].role%32),a*128+int(b.h[0].node%128),a*256+key[24],g*256+(c&255),a*16+4*bucket(b.run)+3*(b.run>0&&b.run1==0),
    a*8+z,c,a,g};
   auto*ptr=acc.ref0(e);
   for(int i=0;i<dim;i++){
    int base=i>=16?v:p1;float q=(base+.5f)/512.;
    auto &cell=state[i*maxid+prior[i]];
    if(cell.frame!=fr){cell=Point1{};cell.frame=fr;}
    for(int damp:{8,48,200}){
     int amp=clamp(int(roundf(cell.grad/((damp+cell.h)*float(eta)))),-24,24);
     (ptr++)->push(y,base,amp,1);
    }
    cell.grad+=y-q;cell.h+=q*(1-q);
    if(cell.h>400){cell.grad*=.5f;cell.h*=.5f;}
   }
   ptr->push(y,p1,0,taps.size());
  });
  acc.write(out,s.i);
 }
}
